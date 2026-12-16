"""Populate the empty disposable Desk preview with one synthetic annual allocation."""

import argparse
from pathlib import Path

import frappe

COMPANY = "جهة تجريبية"
USER = "preview@example.com"


def insert(doctype, **fields):
	return frappe.get_doc(dict(doctype=doctype, **fields)).insert()


def seed():
	from erpnext.accounts.doctype.account_category.account_category import import_account_categories

	if frappe.db.count("Company") or frappe.db.count("Fiscal Year"):
		raise RuntimeError("Preview requires an empty company and fiscal year register")
	frappe.get_doc("User", USER).add_roles("EQAC Budget Reviewer")
	import_account_categories(frappe.get_app_path("erpnext", "accounts", "financial_report_template"))
	if not frappe.db.exists("Warehouse Type", "Transit"):
		insert("Warehouse Type", name="Transit")
	year = insert("Fiscal Year", year="2026", year_start_date="2026-01-01", year_end_date="2026-12-31")
	insert(
		"Company",
		company_name=COMPANY,
		abbr="DEMO",
		default_currency="LYD",
		country="Libya",
		chart_of_accounts="Standard",
		create_chart_of_accounts_based_on="Standard Template",
	)
	department = insert("Department", company=COMPANY, department_name="إدارة التدريب")
	account = frappe.db.get_value("Company", COMPANY, "default_expense_account")
	profile = insert(
		"EQAC Finance Profile",
		company=COMPANY,
		fiscal_year=year.name,
		effective_from="2026-01-01",
		effective_to="2026-12-31",
		version_code="DEMO",
		legal_reference="مرجع تدريبي",
		classifications=[dict(code="D01", arabic_name="تدريب", account=account)],
	)
	profile.submit()
	scope = dict(
		company=COMPANY,
		department=department.name,
		fiscal_year=year.name,
		profile=profile.name,
		effective_date="2026-01-01",
	)
	return approve(scope, [("D01", 10000)])


def chapters():
	if not frappe.db.exists("Company", COMPANY) or frappe.db.exists("Fiscal Year", "2025"):
		raise RuntimeError("Requires the training entity and an unused 2025 fiscal year")
	year = insert("Fiscal Year", year="2025", year_start_date="2025-01-01", year_end_date="2025-12-31")
	account = frappe.db.get_value("Company", COMPANY, "default_expense_account")
	rows = []
	allocations = []
	for number, title in enumerate(
		[
			"الباب الأول — المرتبات وما في حكمها",
			"الباب الثاني — المصروفات التسييرية والتشغيلية",
			"الباب الثالث — التنمية والمشروعات",
			"الباب الرابع — الدعم",
			"الباب الخامس — الطوارئ",
		],
		1,
	):
		root = f"DEMO-{number}"
		rows.append(dict(code=root, arabic_name=title, is_group=1))
		rows.append(dict(code=root + "-G", parent_code=root, arabic_name="مجموعة تدريبية", is_group=1))
		for suffix, amount in [("A", 1000), ("B", 500)]:
			code = root + "-" + suffix
			rows.append(
				dict(code=code, parent_code=root + "-G", arabic_name="بند تجريبي " + suffix, account=account)
			)
			allocations.append((code, number * amount))
	profile = insert(
		"EQAC Finance Profile",
		company=COMPANY,
		fiscal_year=year.name,
		effective_from="2025-01-01",
		effective_to="2025-12-31",
		version_code="CHAPTER-DEMO",
		legal_reference="تدريب فقط",
		classifications=rows,
	)
	profile.submit()
	department = frappe.db.get_value(
		"Department", {"company": COMPANY, "department_name": "إدارة التدريب"}, "name"
	)
	return approve(
		dict(
			company=COMPANY,
			department=department,
			fiscal_year=year.name,
			profile=profile.name,
			effective_date="2025-01-01",
		),
		allocations,
	)


def approve(scope, allocations):
	proposal = insert(
		"EQAC Budget Proposal",
		**scope,
		lines=[
			dict(code=code, requested=amount * 1.25, justification="بيانات تدريبية فقط")
			for code, amount in allocations
		],
	)
	frappe.set_user(USER)
	proposal.submit()
	frappe.set_user("Administrator")
	doc = insert(
		"EQAC Appropriation",
		**scope,
		proposal=proposal.name,
		authority="جهة تدريبية",
		legal_reference="مثال فقط",
		evidence="/private/files/demo.txt",
		lines=[dict(code=code, approved=amount) for code, amount in allocations],
	)
	file = insert(
		"File",
		attached_to_doctype=doc.doctype,
		attached_to_name=doc.name,
		file_name="demo.txt",
		is_private=1,
		content="Synthetic preview only",
	)
	doc.reload()
	doc.evidence = file.file_url
	doc.save()
	frappe.set_user(USER)
	doc.reload().submit()
	return doc.name


if __name__ == "__main__":
	parser = argparse.ArgumentParser()
	parser.add_argument("--chapters", action="store_true")
	args = parser.parse_args()
	frappe.init(site="test-clean.local", sites_path=str(Path("sites").resolve()))
	try:
		if not (frappe.conf.eqac_disposable and frappe.conf.allow_tests):
			raise RuntimeError("Isolated lab only")
		frappe.connect()
		frappe.flags.in_test = True
		try:
			name = chapters() if args.chapters else seed()
			frappe.db.commit()
			print("Synthetic allocation", name)
		except Exception:
			frappe.db.rollback()
			raise
	finally:
		frappe.destroy()
