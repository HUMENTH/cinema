import frappe
from frappe.model.document import Document

from cinema.translit import hindi


class CinemaFilm(Document):
    def before_naming(self):
        if not self.film_key:
            self.film_key = "m:" + frappe.generate_hash(length=10)
        self.origin = self.origin or "IN"
        self.title_hi = self.title_hi or hindi(self.title)
