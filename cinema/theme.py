"""Website Theme and navbar/footer, using only standard Frappe website settings.
Apply: bench --site SITE execute cinema.theme.apply  (undo: clear Website Settings > Website Theme)"""
import frappe

NAME = "Shivam Cinema"
SCSS = """
@import url("https://fonts.googleapis.com/css2?family=Rozha+One&display=swap");
.navbar-brand{font-family:"Rozha One",serif}
body{background:#17060b;color:#f5f0f9}
.navbar{background:#17060b!important;border-bottom:1px solid #4a1b26;position:sticky;top:0;z-index:1020}
.navbar-brand{color:#ffc857!important;font-weight:800;font-size:1.35rem}
.navbar .nav-link,.navbar .navbar-toggler,.navbar .btn-login-area a{color:#f5f0f9!important}
.web-footer{background:#0f0306;border-top:1px solid #4a1b26;color:#aca2b8;padding:1.5rem 0;min-height:0;margin:0}
.web-footer a,.web-footer .footer-powered{color:#aca2b8}
h1,h2,h3,h4,h5,h6,label,.control-label,.dropdown-item{color:#f5f0f9}
.dropdown-menu,.page-card,.card,.web-form,.web-form-container,.web-form-header,.web-form-footer{background:#2a0f17!important;color:#f5f0f9;border-color:#4a1b26!important}
.dropdown-item:hover{background:#4a1b26;color:#ffc857}
.form-control,.page-card input{background:#4a1b26!important;color:#f5f0f9!important;border-color:#3a3148!important}
.btn-primary{background:#ffc857!important;border-color:#ffc857!important;color:#241600!important}
"""


def apply():
    theme = frappe.get_doc("Website Theme", NAME) if frappe.db.exists("Website Theme", NAME) else frappe.new_doc("Website Theme")
    theme.update({"theme": NAME, "module": "Website", "custom": 1, "custom_scss": SCSS})
    theme.save(ignore_permissions=True)
    s = frappe.get_doc("Website Settings")
    print("previous:", repr(s.website_theme), repr(s.brand_html), repr(s.footer_powered), repr(s.copyright))
    s.website_theme = NAME
    s.brand_html = '<img src="/assets/cinema/favicon.svg" alt="" style="height:1.6rem;width:auto;margin-right:.5rem">शिवम सिनेमा'
    s.copyright = "Shivam Dynamics"
    s.footer_powered = "परिवार की फिल्म डायरी"
    s.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print("theme applied:", theme.theme_url)
