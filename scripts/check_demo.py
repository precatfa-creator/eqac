"""Run with the disposable bench's env/bin/python from its root. Always rolls back."""

import os
import sys

import frappe


def check():
	from frappe.desk.notifications import get_open_count

	from eqac.public_finance.demo import ABBR, COMPANY, PROFILE, PROPOSAL, seed_demo

	assert not frappe.db.exists("Company", COMPANY)
	frappe.set_user("Guest")
	try:
		seed_demo()
	except frappe.PermissionError:
		pass
	else:
		raise AssertionError("Guest could seed data")
	finally:
		frappe.set_user("Administrator")

	before = frappe.db.count("GL Entry")
	first = seed_demo()
	assert first["created"]
	assert seed_demo() == {**first, "created": False}
	assert frappe.db.get_value("Company", COMPANY, "abbr") == ABBR
	profile = frappe.get_doc(PROFILE, first["profile"])
	proposal = frappe.get_doc(PROPOSAL, first["proposal"])
	assert profile.docstatus == 1 and len(profile.classifications) == 20
	assert proposal.docstatus == 0 and proposal.profile == profile.name
	assert len(proposal.lines) == 10 and proposal.total_requested == 28125
	for doc in (profile, proposal):
		files = frappe.get_all(
			"File", filters={"attached_to_doctype": doc.doctype, "attached_to_name": doc.name}, pluck="name"
		)
		assert len(files) == 1
		attachment = frappe.get_doc("File", files[0])
		assert attachment.is_private and "DEMO-5-B" in str(attachment.get_content())
	links = get_open_count(PROFILE, profile.name)["count"]["external_links_found"]
	assert {r["doctype"]: r["count"] for r in links} == {PROPOSAL: 1, "EQAC Appropriation": 0}
	for dt in (PROFILE, PROPOSAL, "EQAC Appropriation", "EQAC Budget Event", "EQAC Revenue Assessment"):
		data = frappe.get_meta(dt).get_dashboard_data()
		assert data.transactions
		for group in data.transactions:
			for target in group["items"]:
				assert frappe.get_meta(target).get_field(data.fieldname).options == dt
	assert frappe.db.count("GL Entry") == before
	print("PASS demo seed, permissions, rerun, files and connections", frappe.local.site)


if __name__ == "__main__":
	site = sys.argv[1]
	assert site in ("test-clean.local", "test-hr.local")
	os.chdir("sites")
	frappe.init(site=site, sites_path=os.getcwd())
	assert frappe.conf.eqac_disposable and frappe.conf.allow_tests
	frappe.connect()
	try:
		check()
	finally:
		frappe.db.rollback()
		frappe.destroy()
