import frappe
from frappe.model.document import Document


def admin(user=None):
    return "System Manager" in frappe.get_roles(user or frappe.session.user)


def own(doc, ptype=None, user=None, debug=False):
    """Everyone in the family may read; only the owner may change. Must return True to allow."""
    user = user or frappe.session.user
    if ptype in ("read", "select", "create", "report", "export", "print") or admin(user):
        return True
    # DB value, not the (client supplied) in-memory one
    saved = frappe.db.get_value(doc.doctype, doc.name, "user") if doc.name else None
    return (saved or doc.user) == user


class Own(Document):
    def before_insert(self):
        if not admin() or not self.user:
            self.user = frappe.session.user

    def validate(self):
        if not self.is_new() and self.user != frappe.db.get_value(self.doctype, self.name, "user"):
            frappe.throw("Owner cannot be changed", frappe.PermissionError)
        if self.doctype in ("Cinema Watchlist", "Cinema Review") and frappe.db.exists(self.doctype, {"film": self.film, "user": self.user, "name": ["!=", self.name or ""]}):
            frappe.throw("Already exists")

    def after_insert(self):
        if self.doctype == "Cinema Suggestion":
            frappe.get_doc({"doctype": "Notification Log", "type": "Alert", "for_user": self.to_user, "subject": f"{self.user} ने आपको एक फ़िल्म सुझाई है"}).insert(ignore_permissions=True)
