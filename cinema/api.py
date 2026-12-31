import json
import random
from collections import Counter

import frappe
from frappe.utils import today

from cinema.perms import admin
from cinema.translit import hindi

CARD = ["name", "title", "title_hi", "year", "poster", "rating", "origin"]
LOG, LIST, REV, SUG = "Cinema Watch Log", "Cinema Watchlist", "Cinema Review", "Cinema Suggestion"


def _films(filters=None, or_filters=None, order="year desc, rating desc", start=0, size=36):
    return frappe.get_list("Cinema Film", filters=filters, or_filters=or_filters, fields=CARD, order_by=order, start=start, page_length=size)


def _by_names(names):
    return _films([["name", "in", names]], size=len(names)) if names else []


@frappe.whitelist()
def films(q: str = "", origin: str = "", year: str = "", lang: str = "", seen: str = "", page: int = 0):
    frappe.has_permission("Cinema Film", throw=True)
    f = []
    if origin:
        f.append(["origin", "=", origin])
    if year:
        f.append(["year", "=", int(year)])
    if lang:
        f.append(["languages", "like", f"%{lang}%"])
    if seen:
        mine = frappe.get_all(LOG, {"user": frappe.session.user}, pluck="film")
        f.append(["name", "in" if seen == "1" else "not in", mine or [""]])
    start = int(page) * 36
    if not q:
        return _films(f, start=start)
    like = f"%{q.strip()}%"

    def ids(match):
        return frappe.get_all("Cinema Film", filters=f, or_filters=match, pluck="name", order_by="year desc, rating desc")

    names = ids([["title", "like", like], ["title_hi", "like", like]]) + ids([["cast_text", "like", like]])
    names = list(dict.fromkeys(names))[start:start + 36]
    rows = {x.name: x for x in _by_names(names)}
    return [rows[n] for n in names if n in rows]


@frappe.whitelist()
def home():
    me = frappe.session.user
    released = [["release_date", "<=", today()], ["poster", "is", "set"]]
    return {
        "watchlist": _by_names(frappe.get_all(LIST, {"user": me}, pluck="film", limit=18)),
        "suggested": _by_names(frappe.get_all(SUG, {"to_user": me}, pluck="film", limit=18, order_by="creation desc")),
        "new": _films(released, order="release_date desc", size=18),
        "top": _films(released + [["votes", ">=", 100]], order="rating desc", size=18),
        "holly": _films(released + [["origin", "=", "US"]], order="release_date desc", size=18),
    }


@frappe.whitelist()
def film(name: str):
    doc = frappe.get_doc("Cinema Film", name)
    doc.check_permission("read")
    d = doc.as_dict()
    d.cast = json.loads(d.pop("cast_json") or "[]")
    d.logs = frappe.get_list(LOG, {"film": name}, ["name", "user", "watched_on", "companions"], order_by="watched_on desc", page_length=200)
    d.reviews = frappe.get_list(REV, {"film": name}, ["user", "stars", "review"])
    d.listed = bool(frappe.db.exists(LIST, {"film": name, "user": frappe.session.user}))
    return d


@frappe.whitelist(methods=["POST"])
def log(film: str, date: str = "", companions: str = ""):
    frappe.get_doc({"doctype": LOG, "film": film, "watched_on": date or None, "companions": companions}).insert()
    title = frappe.db.get_value("Cinema Film", film, "title")
    for user in filter(None, companions.split(",")):
        notify(user, f"{frappe.session.user} ने '{title}' आपके साथ देखी बताई है। पुष्टि करें।")


@frappe.whitelist(methods=["POST"])
def unlog(name: str):
    frappe.delete_doc(LOG, name)  # permission checked: owner only


@frappe.whitelist(methods=["POST"])
def toggle_list(film: str):
    old = frappe.db.exists(LIST, {"film": film, "user": frappe.session.user})
    if old:
        frappe.delete_doc(LIST, old)
    else:
        frappe.get_doc({"doctype": LIST, "film": film}).insert()


@frappe.whitelist(methods=["POST"])
def review(film: str, stars: int, text: str = ""):
    old = frappe.db.exists(REV, {"film": film, "user": frappe.session.user})
    doc = frappe.get_doc(REV, old) if old else frappe.new_doc(REV)
    doc.update({"film": film, "stars": max(1, min(5, int(stars))), "review": text})
    doc.save()


@frappe.whitelist(methods=["POST"])
def suggest(film: str, to_user: str, note: str = ""):
    frappe.get_doc({"doctype": SUG, "film": film, "to_user": to_user, "note": note}).insert()


@frappe.whitelist()
def members():
    frappe.has_permission("Cinema Film", throw=True)
    ids = frappe.get_all("Has Role", {"role": "Cinema Member", "parenttype": "User"}, pluck="parent")
    return frappe.get_all("User", {"name": ["in", ids], "enabled": 1}, ["name", "first_name"])


@frappe.whitelist()
def diary(user: str = ""):
    rows = frappe.get_list(LOG, {"user": user or frappe.session.user}, ["film", "watched_on"], order_by="watched_on desc", page_length=1000)
    info = {f.name: f for f in frappe.get_list("Cinema Film", [["name", "in", [r.film for r in rows] or [""]]], CARD + ["runtime"], page_length=1000)}
    year = today()[:4]
    return {
        "items": [dict(info[r.film], date=r.watched_on) for r in rows if r.film in info],
        "views": len(rows),
        "this_year": sum(str(r.watched_on or "").startswith(year) for r in rows),
        "hours": round(sum((info[r.film].runtime or 0) for r in rows if r.film in info) / 60),
    }


@frappe.whitelist(methods=["POST"])
def add_film(title: str, title_hi: str = "", year: int = 0):
    doc = frappe.get_doc({"doctype": "Cinema Film", "film_key": "m:" + frappe.generate_hash(length=10), "title": title, "title_hi": title_hi or hindi(title), "year": int(year or 0), "origin": "IN"})
    doc.insert()
    return doc.name


@frappe.whitelist(methods=["POST"])
def fix_name(en: str, hi: str, film: str = ""):
    frappe.has_permission("Cinema Name Fix", "create", throw=True)
    name, hi = en.strip(), hi.strip()[:140]
    key = name.lower()[:140]
    doc = frappe.get_doc("Cinema Name Fix", key) if frappe.db.exists("Cinema Name Fix", key) else frappe.new_doc("Cinema Name Fix")
    doc.update({"en": key, "hi": hi})
    doc.save()
    if film:
        if frappe.db.get_value("Cinema Film", film, "title") == name:
            frappe.db.set_value("Cinema Film", film, {"title_hi": hi, "title_hi_locked": 1})
        apply_fix(name, hi, film)
    frappe.enqueue("cinema.api.apply_fix", queue="long", en=name, hi=hi, enqueue_after_commit=True)

def notify(user, subject):
    if frappe.db.exists("Has Role", {"parent": user, "role": "Cinema Member"}):
        frappe.get_doc({"doctype": "Notification Log", "type": "Alert", "for_user": user, "subject": subject}).insert(ignore_permissions=True)


def apply_fix(en, hi, film=None):
    names = [film] if film else frappe.get_all("Cinema Film", {"cast_json": ["like", f'%"{en}"%']}, pluck="name")
    for n in names:
        cast = json.loads(frappe.db.get_value("Cinema Film", n, "cast_json") or "[]")
        if any(c[1] == en for c in cast):
            cast = [[c[0], c[1], hi if c[1] == en else c[2], *c[3:]] for c in cast]
            frappe.db.set_value("Cinema Film", n, {"cast_json": json.dumps(cast, ensure_ascii=False), "cast_text": ", ".join(f"{c[1]} {c[2]}" for c in cast[:8])}, update_modified=False)


@frappe.whitelist()
def my_seen():
    return frappe.get_all(LOG, {"user": frappe.session.user}, pluck="film")


@frappe.whitelist(methods=["POST"])
def quick(film: str):
    mine = frappe.get_all(LOG, {"film": film, "user": frappe.session.user}, ["name", "watched_on"])
    if not mine:
        log(film)
        return True
    if len(mine) == 1 and not mine[0].watched_on:  # only an undated tick is removed
        frappe.delete_doc(LOG, mine[0].name)
        return False
    return True


@frappe.whitelist()
def tonight(users: str = "", lang: str = "", minutes: int = 0):
    frappe.has_permission("Cinema Film", throw=True)
    who = [u for u in users.split(",") if u] or [frappe.session.user]
    seen = set(frappe.get_all(LOG, {"user": ["in", who]}, pluck="film"))
    f = [["poster", "is", "set"], ["release_date", "<=", today()], ["votes", ">=", 30], ["rating", ">=", 6.5]]
    if lang:
        f.append(["languages", "like", f"%{lang}%"])
    if int(minutes):
        f.append(["runtime", "between", [1, int(minutes)]])
    pool = [n for n in frappe.get_all("Cinema Film", filters=f, pluck="name", order_by="votes desc", limit=800) if n not in seen]
    return _by_names(random.sample(pool, min(6, len(pool))))


@frappe.whitelist()
def year_report(user: str = ""):
    frappe.has_permission(LOG, throw=True)
    year = today()[:4]
    seen = frappe.get_all(LOG, {"user": user or frappe.session.user, "watched_on": ["between", [f"{year}-01-01", f"{year}-12-31"]]}, pluck="film")
    info = {x.name: x for x in frappe.get_all("Cinema Film", {"name": ["in", seen or [""]]}, ["name", "cast_json", "languages", "runtime"])}
    actors, langs, minutes = Counter(), Counter(), 0
    for n in seen:
        x = info.get(n)
        if x:
            minutes += x.runtime or 0
            actors.update(c[2] or c[1] for c in json.loads(x.cast_json or "[]")[:5])
            langs.update([(x.languages or "-").split(", ")[0]])
    return {"year": year, "count": len(seen), "hours": round(minutes / 60), "actors": actors.most_common(5), "languages": langs.most_common(4)}


def _own_film(name):
    doc = frappe.get_doc("Cinema Film", name)
    if not name.startswith("m:") or (doc.owner != frappe.session.user and not admin()):
        frappe.throw("Only the person who added this film can change it", frappe.PermissionError)
    return doc


@frappe.whitelist(methods=["POST"])
def edit_film(name: str, title: str, title_hi: str = "", year: int = 0, poster: str = ""):
    doc = _own_film(name)
    if poster and not poster.startswith("https://"):
        frappe.throw("Poster must be an https:// link")
    doc.update({"title": title[:140], "title_hi": (title_hi or hindi(title))[:140], "year": int(year or 0), "poster": poster, "title_hi_locked": 1})
    doc.save(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def delete_film(name: str):
    _own_film(name)
    linked = (LOG, LIST, REV, SUG)
    if any(frappe.db.exists(d, {"film": name, "user": ["!=", frappe.session.user]}) for d in linked):
        frappe.throw("Another member has entries for this film")
    for d in linked:
        for row in frappe.get_all(d, {"film": name}, pluck="name"):
            frappe.delete_doc(d, row)
    frappe.delete_doc("Cinema Film", name, ignore_permissions=True)


def remind():
    for f in frappe.get_all("Cinema Film", {"release_date": today()}, ["name", "title"]):
        for user in frappe.get_all(LIST, {"film": f.name}, pluck="user"):
            notify(user, f"आज रिलीज: {f.title}")
