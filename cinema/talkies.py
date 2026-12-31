import random

import frappe
from frappe.utils import today

LOG = "Cinema Watch Log"
CARD = ["name", "title", "title_hi", "year", "poster"]


def _me():
    frappe.has_permission(LOG, throw=True)
    return frappe.session.user


@frappe.whitelist()
def timeline():
    me = _me()
    films = frappe.db.sql("select year, count(*) from `tabCinema Film` where year between 1896 and %s group by year order by year", int(today()[:4]))
    seen = dict(frappe.db.sql("select f.year, count(distinct f.name) from `tabCinema Watch Log` l join `tabCinema Film` f on f.name=l.film where l.user=%s group by f.year", me))
    return [[y, n, seen.get(y, 0)] for y, n in films]


@frappe.whitelist()
def year_films(year: int):
    me = _me()
    rows = frappe.get_all("Cinema Film", {"year": year, "poster": ["is", "set"]}, CARD, order_by="votes desc", limit=30)
    seen = set(frappe.get_all(LOG, {"user": me}, pluck="film"))
    return [dict(r, seen=r.name in seen) for r in rows]


@frappe.whitelist()
def tickets():
    return frappe.db.sql("select l.name ticket, l.watched_on, f.name, f.title, f.title_hi, f.year, f.poster from `tabCinema Watch Log` l join `tabCinema Film` f on f.name=l.film where l.user=%s order by l.creation desc limit 200", _me(), as_dict=True)


@frappe.whitelist()
def puzzle():
    _me()
    pool = frappe.get_all("Cinema Film", {"poster": ["is", "set"], "votes": [">=", 100]}, CARD, order_by="votes desc", limit=600)
    rng = random.Random(today())
    options = rng.sample(pool, min(4, len(pool)))
    answer = options[0]
    rng.shuffle(options)
    return {"poster": answer.poster, "answer": answer.name, "options": options} if options else {}
