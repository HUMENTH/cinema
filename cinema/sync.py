"""Daily TMDB sync. Put "tmdb_key" in site_config.json."""
import json

import frappe
import requests
from frappe.utils import add_days, getdate, now_datetime

from cinema.say import speak
from cinema.translit import hindi


def key():
    """Cinema Settings first; site_config is the old place."""
    return frappe.get_doc("Cinema Settings").get_password("tmdb_key", raise_exception=False) or frappe.conf.tmdb_key


def api(path, **params):
    params["api_key"] = key()
    for _ in range(8):  # connections to TMDB often reset
        try:
            r = requests.get("https://api.themoviedb.org/3" + path, params=params, timeout=20)
            return r.json() if r.ok else {}
        except requests.RequestException:
            pass
    return {}


def upsert(tmdb_id, origin):
    m = api(f"/movie/{tmdb_id}", append_to_response="credits,translations,release_dates,videos")
    if not m:
        return
    hi = next((t["data"] for t in m["translations"]["translations"] if t["iso_639_1"] == "hi"), {})
    india = [d for r in m["release_dates"]["results"] if r["iso_3166_1"] == "IN" for d in r["release_dates"]]
    if origin == "US" and not (india and hi.get("title")):
        return
    name = frappe.db.get_value("Cinema Film", {"tmdb_id": tmdb_id})
    doc = frappe.get_doc("Cinema Film", name) if name else frappe.new_doc("Cinema Film")
    if not name:
        doc.film_key, doc.origin = f"t:{tmdb_id}", origin
    credits = m["credits"]
    cast = [[c["id"], c["name"], hindi(c["name"]), c.get("character"), c.get("profile_path")] for c in credits["cast"][:20]]
    doc.update({
        "tmdb_id": tmdb_id, "title": m["title"][:140], "title_hi": doc.title_hi if doc.title_hi_locked else speak(m["title"], m.get("original_language"), hi.get("title") or doc.title_hi),
        "release_date": m.get("release_date") or None, "year": int((m.get("release_date") or "0")[:4]),
        "poster": "https://image.tmdb.org/t/p/w342" + m["poster_path"] if m.get("poster_path") else "",
        "backdrop": m.get("backdrop_path"), "overview": m.get("overview"), "overview_hi": hi.get("overview"),
        "runtime": m.get("runtime"), "budget": m.get("budget"), "revenue": m.get("revenue"),
        "original_language": m.get("original_language"), "rating": m.get("vote_average"), "votes": m.get("vote_count"),
        "languages": ", ".join(x["english_name"] for x in m.get("spoken_languages", [])),
        "genres": ", ".join(g["name"] for g in m.get("genres", [])),
        "certificate": next((d["certification"] for d in india if d.get("certification")), ""),
        "director": ", ".join(c["name"] for c in credits["crew"] if c["job"] == "Director")[:140],
        "cast_text": ", ".join(f"{c[1]} {c[2]}" for c in cast[:8]), "cast_json": json.dumps(cast, ensure_ascii=False),
        "trailer": next((v["key"] for v in m["videos"]["results"] if v["site"] == "YouTube" and v["type"] == "Trailer"), ""),
        "tmdb_synced": now_datetime(),
    })
    doc.save(ignore_permissions=True)


def daily():
    if not key():
        return
    year = getdate().year
    for origin in ("IN", "US"):
        key = "primary_release_date" if origin == "IN" else "release_date"
        flt = {"with_origin_country": origin, key + ".gte": f"{year - 1}-01-01", key + ".lte": f"{year + 1}-12-31"}
        if origin == "US":
            flt["region"] = "IN"
        page, pages = 1, 1
        while page <= min(pages, 500):
            r = api("/discover/movie", page=page, **flt)
            pages = r.get("total_pages", pages)
            for m in r.get("results", []):
                if not frappe.db.exists("Cinema Film", {"tmdb_id": m["id"], "tmdb_synced": [">", add_days(now_datetime(), -7)]}):
                    upsert(m["id"], origin)
            frappe.db.commit()
            page += 1
    # TMDB terms: nothing cached longer than 6 months
    if not frappe.db.get_single_value("Cinema Settings", "purge_old"):
        frappe.db.commit()
        return
    for name in frappe.get_all("Cinema Film", {"tmdb_synced": ["<", add_days(now_datetime(), -180)]}, pluck="name"):
        frappe.db.set_value("Cinema Film", name, {"poster": "", "backdrop": "", "overview": "", "overview_hi": "", "cast_json": "[]", "cast_text": "", "tmdb_synced": None})
    frappe.db.commit()


def refresh():
    """Hourly: renew the oldest TMDB data long before the 180-day purge (80 x 24 a day)."""
    if not key():
        return
    for f in frappe.get_all("Cinema Film", {"tmdb_synced": ["<", add_days(now_datetime(), -90)]}, ["tmdb_id", "origin"], order_by="tmdb_synced asc", limit=80):
        upsert(f.tmdb_id, f.origin)
        frappe.db.commit()
