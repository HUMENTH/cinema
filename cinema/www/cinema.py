import frappe

no_cache = 1


def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/cinema"
        raise frappe.Redirect
    context.csrf = frappe.sessions.get_csrf_token()
    context.me = frappe.session.user
    context.full_width = 1
    context.no_breadcrumbs = 1
    frappe.db.commit()
