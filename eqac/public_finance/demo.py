"""Opt-in training records. Never seed on installation or impersonate a reviewer."""

import frappe
from frappe import _
from frappe.utils import getdate

COMPANY = "جهة تدريبية — EQAC DEMO"
ABBR = "EQDM"
VERSION = "EQAC-DEMO-V1"
PROFILE = "EQAC Finance Profile"
PROPOSAL = "EQAC Budget Proposal"
CHAPTERS = (
	"الباب الأول — المرتبات وما في حكمها",
	"الباب الثاني — المصروفات التسييرية والتشغيلية",
	"الباب الثالث — التنمية والمشروعات",
	"الباب الرابع — الدعم",
	"الباب الخامس — الطوارئ",
)


def _insert(doctype, **fields):
	return frappe.get_doc({"doctype": doctype, **fields}).insert()


def _year():
	# Reuse a global year without changing any existing company assignments.
	for name in frappe.get_list(
		"Fiscal Year",
		filters={"disabled": 0},
		pluck="name",
		order_by="year_start_date desc",
		limit_page_length=0,
	):
		year = frappe.get_doc("Fiscal Year", name)
		if not year.companies and year.year_start_date <= getdate() <= year.year_end_date:
			return year
	if frappe.db.count("Fiscal Year"):
		frappe.throw(_("An active unrestricted fiscal year covering today is required."))
	current = getdate().year
	return _insert(
		"Fiscal Year", year=str(current), year_start_date=f"{current}-01-01", year_end_date=f"{current}-12-31"
	)


def _attach(doc, filename, content):
	_insert(
		"File",
		attached_to_doctype=doc.doctype,
		attached_to_name=doc.name,
		file_name=filename,
		is_private=1,
		content=content,
	)


def _existing():
	if frappe.db.get_value("Company", COMPANY, "abbr") == ABBR:
		profile = frappe.db.get_value(PROFILE, {"company": COMPANY, "version_code": VERSION, "docstatus": 1})
		if profile:
			frappe.get_doc(PROFILE, profile).check_permission("read")
			proposals = frappe.get_list(
				PROPOSAL,
				filters={"company": COMPANY, "profile": profile, "docstatus": ["!=", 2]},
				pluck="name",
				order_by="creation asc",
				limit_page_length=1,
			)
			if proposals:
				return {"profile": profile, "proposal": proposals[0], "created": False}
	frappe.throw(_("The demo company or abbreviation is in use. No records were changed."))


@frappe.whitelist(methods=["POST"])
def seed_demo():
	frappe.only_for("System Manager")
	for doctype in ("Company", "Department", PROFILE, PROPOSAL, "File"):
		frappe.has_permission(doctype, "create", throw=True)
	frappe.has_permission(PROFILE, "submit", throw=True)

	# The unique company name also prevents two simultaneous requests from seeding twice.
	if frappe.db.exists("Company", COMPANY) or frappe.db.exists("Company", {"abbr": ABBR}):
		return _existing()
	year = _year()
	if not frappe.db.count("Account Category"):
		from erpnext.accounts.doctype.account_category.account_category import import_account_categories

		import_account_categories(frappe.get_app_path("erpnext", "accounts", "financial_report_template"))
	if not frappe.db.exists("Warehouse Type", "Transit"):
		_insert("Warehouse Type", name="Transit")
	company = _insert(
		"Company",
		company_name=COMPANY,
		abbr=ABBR,
		default_currency="LYD",
		country="Libya",
		chart_of_accounts="Standard",
		create_chart_of_accounts_based_on="Standard Template",
	)
	dept = _insert("Department", company=company.name, department_name="إدارة التدريب المالي")
	account = frappe.db.get_value("Company", company.name, "default_expense_account")
	rows, lines, mappings = [], [], []
	classification_csv = ["code,parent_code,arabic_name"]
	request_csv = ["code,requested_LYD,justification"]
	for number, title in enumerate(CHAPTERS, 1):
		root = f"DEMO-{number}"
		group = root + "-G"
		rows.extend(
			[
				dict(code=root, arabic_name=title, is_group=1),
				dict(code=group, parent_code=root, arabic_name="مجموعة تدريبية", is_group=1),
			]
		)
		classification_csv.extend([f"{root},,{title}", f"{group},{root},مجموعة تدريبية"])
		for suffix, amount in (("A", 1250), ("B", 625)):
			code = f"{root}-{suffix}"
			label = f"بند تجريبي {suffix}"
			rows.append(dict(code=code, parent_code=group, arabic_name=label, account=account))
			mappings.append(dict(code=code, department=dept.name, account=account))
			lines.append(dict(code=code, requested=number * amount, justification="للتدريب فقط"))
			classification_csv.append(f"{code},{group},{label}")
			request_csv.append(f"{code},{number * amount},للتدريب فقط")

	scope = dict(company=company.name, fiscal_year=year.name)
	profile = _insert(
		PROFILE,
		**scope,
		effective_from=year.year_start_date,
		effective_to=year.year_end_date,
		version_code=VERSION,
		legal_reference="مثال تدريبي فقط — لا يمثل قرارًا ماليًا",
		classifications=rows,
		department_mappings=mappings,
	)
	profile.submit()
	proposal = _insert(
		PROPOSAL,
		**scope,
		department=dept.name,
		profile=profile.name,
		effective_date=year.year_start_date,
		lines=lines,
	)
	_attach(profile, "eqac-demo-classifications.csv", "\ufeff" + "\n".join(classification_csv))
	_attach(proposal, "eqac-demo-proposal.csv", "\ufeff" + "\n".join(request_csv))
	return {"profile": profile.name, "proposal": proposal.name, "created": True}
