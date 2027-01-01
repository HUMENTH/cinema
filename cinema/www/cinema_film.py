import json

import frappe

from cinema.offline import base

no_cache = 1


def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/cinema"
        raise frappe.Redirect
    doc = frappe.get_doc("Cinema Film", frappe.form_dict.name)
    doc.check_permission("read")
    context.film = doc
    context.img = base()
    context.cast = json.loads(doc.cast_json or "[]")
    context.title = doc.title_hi or doc.title
    context.full_width = 1
    context.no_breadcrumbs = 1
