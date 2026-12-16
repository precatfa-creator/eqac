import frappe

from eqac.hooks import QAA_ICON


def set_branding():
	# Frappe's get_app_logo() ignores app_logo_url once more than two apps declare one, so the
	# navbar and login logo must come from Website Settings. Only fill it when empty, so a site
	# administrator's own logo is kept.
	if not frappe.db.get_single_value("Website Settings", "app_logo"):
		frappe.db.set_single_value("Website Settings", "app_logo", QAA_ICON)
