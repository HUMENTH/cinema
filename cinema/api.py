import json

import frappe
from frappe.utils import today

from cinema.translit import hindi

CARD = ["name", "title", "title_hi", "year", "poster", "rating", "origin"]
LOG, LIST, REV, SUG = "Cinema Watch Log", "Cinema Watchlist", "Cinema Review", "Cinema Suggestion"


def _films(filters=None, or_filters=None, order="year desc, rating desc", start=0, size=36):
    return frappe.get_list("Cinema Film", filters=filters, or_filters=or_filters, fields=CARD, order_by=order, start=start, page_length=size)


def _by_names(names):
    return _films([["name", "in", names]], size=len(names)) if names else []


@frappe.whitelist()
def films(q: str = "", origin: str = "", year: str = "", lang: str = "", seen: str = "", page: int = 0):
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
    like = f"%{q.strip()}%"  # title matches first, then cast matches
    rows = _films(f, [["title", "like", like], ["title_hi", "like", like]], size=200)
    seen_names = {r.name for r in rows}
    rows += [r for r in _films(f, [["cast_text", "like", like]], size=200) if r.name not in seen_names]
    return rows[start:start + 36]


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
    d.logs = frappe.get_list(LOG, {"film": name}, ["name", "user", "watched_on"], order_by="watched_on desc", page_length=200)
    d.reviews = frappe.get_list(REV, {"film": name}, ["user", "stars", "review"])
    d.listed = bool(frappe.db.exists(LIST, {"film": name, "user": frappe.session.user}))
    return d


@frappe.whitelist(methods=["POST"])
def log(film: str, date: str = ""):
    frappe.get_doc({"doctype": LOG, "film": film, "watched_on": date or None}).insert()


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
def fix_name(en: str, hi: str):
    en = en.strip().lower()[:140]
    doc = frappe.get_doc("Cinema Name Fix", en) if frappe.db.exists("Cinema Name Fix", en) else frappe.new_doc("Cinema Name Fix")
    doc.update({"en": en, "hi": hi.strip()})
    doc.save()
