import frappe
from frappe.model.document import Document


class CinemaSettings(Document):
	def on_update(self):
		if self.offline and self.has_value_changed("offline"):
			frappe.enqueue("cinema.offline.step", queue="long", timeout=1800, enqueue_after_commit=True)
		from cinema.sync import api

		if self.get_password("tmdb_key", raise_exception=False) and not api("/configuration"):
			frappe.msgprint("TMDB did not accept this key, or could not be reached. Please check it.", indicator="orange")
