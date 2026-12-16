"""Opt-in permission setup for a site's restricted finance preparers."""

import frappe
from frappe.permissions import add_permission


def enable_preparer_lookups():
	"""Add selection only. Keep existing site-managed permission rows intact."""
	frappe.only_for("System Manager")
	role = "EQAC Finance Preparer"
	created = []
	for doctype in ("Fiscal Year", "Department", "Account"):
		if any(row.role == role and not row.permlevel for row in frappe.get_meta(doctype).permissions):
			continue
		if add_permission(doctype, role, ptype="select"):
			frappe.clear_cache(doctype=doctype)
			created.append(doctype)
	return created


def install_purchase_links():
	"""Explicit setup for sites that want purchase-order commitment controls."""
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	frappe.only_for("System Manager")
	create_custom_fields(
		{
			"Purchase Order Item": [
				{
					"fieldname": "custom_eqac_commitment",
					"fieldtype": "Link",
					"options": "EQAC Budget Event",
					"label": "EQAC Commitment",
					"insert_after": "cost_center",
					"no_copy": 1,
					"search_index": 1,
				}
			],
		}
	)
	frappe.db.add_index("Purchase Order Item", ["custom_eqac_commitment", "docstatus"], "eqac_po_commitment")


def install_payment_links():
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	frappe.only_for("System Manager")
	create_custom_fields(
		{
			"Payment Entry Reference": [
				{
					"fieldname": "custom_eqac_order",
					"fieldtype": "Link",
					"options": "EQAC Budget Event",
					"label": "EQAC Payment Order",
					"insert_after": "allocated_amount",
					"no_copy": 1,
				}
			],
		}
	)
