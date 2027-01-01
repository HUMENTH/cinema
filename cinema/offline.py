"""Offline mode: TMDB images kept on this server and renewed every 5 months (TMDB allows 6)."""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import frappe
import requests
from frappe.utils.file_lock import LockTimeoutError
from frappe.utils.synchronization import filelock

TMDB = "https://image.tmdb.org/t/p/"
SAFE = re.compile(r"^w\d+/[\w-]+\.\w+$")
DAY = 86400


def enabled():
    return bool(frappe.db.get_single_value("Cinema Settings", "offline"))


def base():
    return "/files/tmdb/" if enabled() else TMDB


def wanted():
    out = set()
    for poster, backdrop, cast in frappe.db.sql("select poster, backdrop, cast_json from `tabCinema Film`"):
        if poster and poster.startswith(TMDB):
            out.add(poster[len(TMDB):])
        if backdrop:
            out.add("w780" + backdrop)
        out.update("w185" + c[4] for c in json.loads(cast or "[]") if len(c) > 4 and c[4])
    return {k for k in out if SAFE.match(k)}


def fetch(name, dest):  # runs in a thread: no frappe calls here
    for _ in range(6):
        try:
            r = requests.get(TMDB + name, timeout=20)
            if r.status_code == 200:
                tmp = dest.with_suffix(".tmp")
                tmp.write_bytes(r.content)
                tmp.replace(dest)
                return True
            if r.status_code == 404:
                return False
        except requests.RequestException:
            pass
    return False


def folder():
    """Images live outside public/files, linked in: site backups do not follow the link."""
    link = Path(frappe.get_site_path("public", "files", "tmdb")).absolute()
    store = Path(frappe.get_site_path("tmdb-images")).resolve()
    if link.is_dir() and not link.is_symlink() and not store.exists():
        link.rename(store)
    store.mkdir(exist_ok=True)
    if not link.is_symlink():
        link.symlink_to(store)
    return store


def step(budget=1200, force=False):
    try:
        with filelock("cinema_offline", timeout=1):
            _step(budget, force)
    except LockTimeoutError:
        pass


def _step(budget, force):
    on = force or enabled()
    old = Path(frappe.get_site_path("public", "files", "tmdb"))
    if not on and not (old.exists() or Path(frappe.get_site_path("tmdb-images")).exists()):
        return
    top = folder()
    now, need = time.time(), wanted()
    have = {p.relative_to(top).as_posix(): p.stat().st_mtime for p in top.rglob("*") if p.is_file()}
    purge = frappe.db.get_single_value("Cinema Settings", "purge_old")
    for name in [n for n, at in have.items() if n not in need or (purge and now - at > 180 * DAY)]:
        (top / name).unlink(missing_ok=True)
        del have[name]
    if not on:
        return
    order = {"w342": 0, "w780": 1}  # posters first
    todo = sorted((k for k in need if k not in have or now - have[k] > 150 * DAY), key=lambda k: order.get(k.split("/")[0], 2))
    kept, done = len(have), 0
    with ThreadPoolExecutor(8) as pool:
        for i in range(0, len(todo), 200):
            if time.time() - now > budget:
                break
            batch = todo[i:i + 200]
            for k in batch:
                (top / k).parent.mkdir(parents=True, exist_ok=True)
            done += sum(ok and k not in have for k, ok in zip(batch, pool.map(lambda k: fetch(k, top / k), batch)))
            frappe.db.set_single_value("Cinema Settings", "offline_status", f"{kept + done} of {len(need)} images on this server")
            frappe.db.commit()
