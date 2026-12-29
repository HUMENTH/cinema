import frappe


def after_install():
    frappe.db.set_value("Role", "Cinema Member", "desk_access", 0)


def add_family(domain: str = "shivamdynamics.com"):
    for name in ("Mammi", "Papa", "Himanshu", "Shivam", "Ajay"):
        email = f"{name.lower()}@{domain}"
        if not frappe.db.exists("User", email):
            frappe.get_doc({"doctype": "User", "email": email, "first_name": name, "send_welcome_email": 0, "roles": [{"role": "Cinema Member"}]}).insert(ignore_permissions=True)
    frappe.db.commit()
