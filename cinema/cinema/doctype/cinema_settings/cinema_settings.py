import frappe
from frappe.model.document import Document


class CinemaSettings(Document):
	def on_update(self):
		from cinema.sync import api

		if self.get_password("tmdb_key", raise_exception=False) and not api("/configuration"):
			frappe.msgprint("TMDB did not accept this key, or could not be reached. Please check it.", indicator="orange")
