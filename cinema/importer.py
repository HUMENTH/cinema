"""One-time import from the standalone app's SQLite file."""
import json
import sqlite3
from datetime import datetime

import frappe

from cinema.translit import hindi


def run(path: str, domain: str = "shivamdynamics.com", users: dict | None = None):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    names = {}
    for table in ("tr", "fix"):  # fix wins
        names.update({r["en"].lower()[:140]: r["hi"] for r in db.execute(f"SELECT en, hi FROM {table}") if r["en"] != "_built"})
    for en, hi in names.items():
        if not frappe.db.exists("Cinema Name Fix", en):
            frappe.get_doc({"doctype": "Cinema Name Fix", "name": en, "en": en, "hi": hi}).db_insert()
    frappe.db.commit()
    people = {r["id"]: r["hi"] for r in db.execute("SELECT * FROM person") if r["hi"]}
    rows = db.execute("SELECT f.*, d.j, d.at FROM films f LEFT JOIN detail d ON d.tmdb = f.tmdb")
    for i, f in enumerate(rows):
        if frappe.db.exists("Cinema Film", f["id"]):
            continue
        d = json.loads(f["j"]) if f["j"] else {}
        cast = [[c[0], c[1], people.get(c[0]) or hindi(c[1], names), c[2], c[3]] for c in d.get("cast", [])]
        cast = cast or [[0, n, hindi(n, names), "", None] for n in (f["cast_en"] or "").split(", ") if n]
        th = f["title_hi"] or ""
        frappe.get_doc({
            "doctype": "Cinema Film", "name": f["id"], "film_key": f["id"], "title": (f["title_en"] or th)[:140],
            "title_hi": (th if any("\u0900" <= ch <= "\u097f" for ch in th) else hindi(f["title_en"], names))[:140],
            "year": f["year"] or 0, "origin": f["origin"] or "IN", "poster": f["poster"], "tmdb_id": f["tmdb"] or 0,
            "languages": f["langs_en"], "cast_text": ", ".join(f"{c[1]} {c[2]}" for c in cast[:8]), "cast_json": json.dumps(cast, ensure_ascii=False),
            "release_date": d.get("release_date") or None, "rating": d.get("vote_average"), "votes": d.get("vote_count"),
            "overview": d.get("overview"), "overview_hi": d.get("hi_overview"), "backdrop": d.get("backdrop_path"),
            "runtime": d.get("runtime"), "budget": d.get("budget"), "revenue": d.get("revenue"), "certificate": d.get("cert"),
            "original_language": d.get("original_language"), "genres": ", ".join(d.get("genres", [])),
            "director": ", ".join(d.get("director", []))[:140], "trailer": d.get("trailer"),
            "tmdb_synced": datetime.fromtimestamp(f["at"]) if f["at"] else None,
        }).db_insert()
        if i % 1000 == 0:
            frappe.db.commit()
            print(i)
    for v in db.execute("SELECT * FROM views"):
        member = v["member"] or "Himanshu"
        user = (users or {}).get(member) or f"{member.lower()}@{domain}"
        key = f"import-{v['id']}"
        if frappe.db.exists("User", user) and frappe.db.exists("Cinema Film", v["film_id"]) and not frappe.db.exists("Cinema Watch Log", key):
            frappe.get_doc({"doctype": "Cinema Watch Log", "name": key, "owner": user, "user": user, "film": v["film_id"], "watched_on": v["date"] or None}).db_insert()
    frappe.db.commit()
