import frappe
from frappe.tests import UnitTestCase

from cinema.perms import own


class TestOwn(UnitTestCase):
    def test_only_owner_can_change(self):
        doc = frappe._dict(doctype="Cinema Watch Log", name=None, user="a@example.com")
        self.assertFalse(own(doc, "write", "b@example.com"))
        self.assertTrue(own(doc, "write", "a@example.com"))
        self.assertTrue(own(doc, "read", "b@example.com"))
