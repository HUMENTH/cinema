import frappe
from frappe.utils import today

from cinema.offline import base

no_cache = 1
CARD = ["name", "title", "title_hi", "year", "poster"]


def get_context(context):
    context.title = "Shivam Cinema"
    context.img = base()
    context.full_width = 1
    context.no_breadcrumbs = 1
    context.guest = frappe.session.user == "Guest"
    context.member = not context.guest and bool({"Cinema Member", "System Manager"} & set(frappe.get_roles()))
    if context.guest:
        # public catalogue only: no cast, no family data
        released = [["release_date", "<=", today()], ["poster", "is", "set"]]

        def q(extra, order):
            return frappe.get_all("Cinema Film", filters=released + extra, fields=CARD, order_by=order, limit=18)

        context.rails = [
            ("नई रिलीज · New releases", q([], "release_date desc")),
            ("ऊँची रेटिंग · Top rated", q([["votes", ">=", 100]], "rating desc")),
            ("हॉलीवुड · Hollywood", q([["origin", "=", "US"]], "release_date desc")),
        ]
    elif context.member:
        context.me = frappe.session.user
        context.csrf = frappe.sessions.get_csrf_token()
        frappe.db.commit()
