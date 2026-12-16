"""Run only in an initialized disposable Frappe test site with ERPNext installed."""

import unittest

import frappe

from .eqac_finance_profile import get_effective_profile, review_account


class TestFinanceProfile(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		if not frappe.conf.allow_tests or not frappe.local.site.startswith("test"):
			raise unittest.SkipTest("Requires disposable test site")
		cls.addClassCleanup(frappe.db.rollback)
		from erpnext.accounts.doctype.account_category.account_category import import_account_categories

		import_account_categories(frappe.get_app_path("erpnext", "accounts", "financial_report_template"))
		if not frappe.db.exists("Warehouse Type", "Transit"):
			frappe.get_doc({"doctype": "Warehouse Type", "name": "Transit"}).insert()
		cls.year = (
			frappe.get_doc(
				{
					"doctype": "Fiscal Year",
					"year": "EQAC Test 2096",
					"year_start_date": "2096-01-01",
					"year_end_date": "2096-12-31",
				}
			)
			.insert()
			.name
		)
		cls.accounts = []
		for abbr in ("EQA", "EQB"):
			company = frappe.get_doc(
				{
					"doctype": "Company",
					"company_name": "Test " + abbr,
					"abbr": abbr,
					"default_currency": "LYD",
					"country": "Libya",
					"chart_of_accounts": "Standard",
					"create_chart_of_accounts_based_on": "Standard Template",
				}
			).insert()
			cls.accounts.append(frappe.db.get_value("Company", company.name, "default_expense_account"))
		assert all(cls.accounts)

	def profile(self):
		return frappe.get_doc(
			{
				"doctype": "EQAC Finance Profile",
				"company": "Test EQA",
				"fiscal_year": self.year,
				"effective_from": "2096-01-01",
				"effective_to": "2096-12-31",
				"version_code": "TEST",
				"legal_reference": "Synthetic",
				"classifications": [
					{"code": "G", "arabic_name": "مجموعة", "is_group": 1},
					{"code": "L", "arabic_name": "بند", "parent_code": "G", "account": self.accounts[0]},
				],
			}
		)

	def test_lifecycle(self):
		doc = self.profile().insert()
		doc.submit()
		self.assertEqual(doc.reload().docstatus, 1)
		doc.cancel()
		self.assertEqual(doc.reload().docstatus, 2)

	def test_wrong_company(self):
		doc = self.profile()
		doc.classifications[1].account = self.accounts[1]
		with self.assertRaises(frappe.ValidationError):
			doc.insert()

	def test_dates(self):
		doc = self.profile()
		doc.effective_to = "2097-01-01"
		with self.assertRaises(frappe.ValidationError):
			doc.insert()

	def test_hierarchy(self):
		for changes in ({"code": " G "}, {"parent_code": "X"}, {"account": None}):
			doc = self.profile()
			doc.classifications[1].update(changes)
			with self.assertRaises(frappe.ValidationError):
				doc.validate()

	def test_cycle(self):
		doc = self.profile()
		doc.classifications[0].parent_code = "G"
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def test_arabic_catalog(self):
		import csv

		with open(frappe.get_app_path("eqac", "translations", "ar.csv"), encoding="utf-8") as catalog:
			for source, expected in csv.reader(catalog):
				with self.subTest(source=source):
					self.assertEqual(frappe._(source, lang="ar"), expected)

	def setUp(self):
		frappe.db.savepoint("profile_test")
		self.addCleanup(frappe.db.rollback, save_point="profile_test")

	def test_version_periods(self):
		first = self.profile()
		first.effective_to = "2096-06-30"
		first.insert().submit()
		next_version = self.profile()
		next_version.version_code = "NEXT"
		next_version.effective_from = "2096-06-30"
		next_version.insert()
		with self.assertRaisesRegex(frappe.ValidationError, "already covers"):
			next_version.submit()
		next_version.reload()
		next_version.effective_from = "2096-07-01"
		next_version.save().submit()
		self.assertEqual(next_version.docstatus, 1)

	def test_duplicate_version_and_replacement(self):
		first = self.profile()
		first.effective_to = "2096-06-30"
		first.insert().submit()
		second = self.profile()
		second.version_code = " TEST "
		second.effective_from = "2096-07-01"
		second.insert()
		with self.assertRaisesRegex(frappe.ValidationError, "already submitted"):
			second.submit()
		first.cancel()
		second.reload().submit()

	def test_company_user_permission(self):
		one = self.profile().insert()
		other = self.profile()
		other.company = "Test EQB"
		other.classifications[1].account = self.accounts[1]
		other.insert()
		one.submit()
		other.submit()
		reader = frappe.get_doc(
			{
				"doctype": "User",
				"email": "eqac-reader@example.com",
				"first_name": "Reader",
				"send_welcome_email": 0,
				"roles": [{"role": "Accounts Manager"}],
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": reader.name,
				"allow": "Company",
				"for_value": one.company,
				"apply_to_all_doctypes": 1,
			}
		).insert()
		self.addCleanup(frappe.set_user, frappe.session.user)
		frappe.set_user(reader.name)
		self.assertTrue(one.has_permission("read"))
		self.assertFalse(one.has_permission("write"))
		self.assertFalse(one.has_permission("submit"))
		self.assertFalse(other.has_permission("read"))
		self.assertEqual(frappe.get_list(one.doctype, pluck="name"), [one.name])
		self.assertIsNone(get_effective_profile(other.company, self.year, "2096-04-01"))
		visible = get_effective_profile(one.company, self.year, "2096-04-01")
		self.assertEqual(visible.name, one.name)

	def test_effective_lookup(self):
		doc = self.profile()
		doc.effective_from = "2096-02-29"
		doc.effective_to = "2096-03-01"
		doc.insert()

		def lookup(day):
			return get_effective_profile(doc.company, self.year, day)

		self.assertIsNone(lookup("2096-02-29"))
		doc.submit()
		self.assertIsNone(lookup("2096-02-28"))
		self.assertEqual(lookup("2096-02-29").name, doc.name)
		self.assertEqual(lookup("2096-03-01").name, doc.name)
		self.assertIsNone(lookup("2096-03-02"))
		with self.assertRaises(frappe.ValidationError):
			lookup(None)
		doc.cancel()
		self.assertIsNone(lookup("2096-02-29"))

	def department(self, company="Test EQA", **fields):
		return (
			frappe.get_doc(
				{
					"doctype": "Department",
					"department_name": "EQAC Unit",
					"company": company,
					**fields,
				}
			)
			.insert()
			.name
		)

	def test_department_override(self):
		doc = self.profile()
		unit = self.department()
		account = frappe.db.get_value(
			"Account",
			{
				"company": doc.company,
				"is_group": 0,
				"name": ["!=", self.accounts[0]],
			},
		)
		self.assertTrue(account)
		doc.append("department_mappings", {"code": " L ", "department": unit, "account": account})
		doc.insert().submit()
		args = (doc.company, self.year, "2096-06-01", "L")
		self.assertEqual(review_account(*args), self.accounts[0])
		self.assertEqual(review_account(*args, unit), account)
		other = self.department(department_name="Unmapped")
		self.assertEqual(review_account(*args, other), self.accounts[0])
		frappe.db.set_value("Account", account, "disabled", 1)
		with self.assertRaises(frappe.ValidationError):
			review_account(*args, unit)
		frappe.db.set_value("Department", other, "disabled", 1)
		with self.assertRaises(frappe.ValidationError):
			review_account(*args, other)

	def test_invalid_department_mappings(self):
		unit = self.department()
		foreign = self.department("Test EQB")
		group = self.department(department_name="Parent", is_group=1)
		disabled = self.department(department_name="Inactive", disabled=1)
		base = {"code": "L", "department": unit, "account": self.accounts[0]}
		for changes in (
			{"code": "G"},
			{"code": "X"},
			{"department": foreign},
			{"department": group},
			{"department": disabled},
			{"account": self.accounts[1]},
		):
			with self.subTest(changes=changes):
				doc = self.profile()
				doc.append("department_mappings", {**base, **changes})
				with self.assertRaises(frappe.ValidationError):
					doc.validate()
		doc = self.profile()
		for _ in range(2):
			doc.append("department_mappings", base.copy())
		with self.assertRaisesRegex(frappe.ValidationError, "Only one account"):
			doc.validate()

	def test_preparer_can_only_draft(self):
		preparer = frappe.get_doc(
			{
				"doctype": "User",
				"email": "eqac-preparer@example.com",
				"first_name": "Preparer",
				"send_welcome_email": 0,
				"roles": [{"role": "EQAC Finance Preparer"}],
			}
		).insert()
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": preparer.name,
				"allow": "Company",
				"for_value": "Test EQA",
				"apply_to_all_doctypes": 1,
			}
		).insert()
		self.addCleanup(frappe.set_user, frappe.session.user)
		frappe.set_user(preparer.name)
		doc = self.profile().insert()
		doc.legal_reference = "Updated"
		doc.save()
		with self.assertRaises(frappe.PermissionError):
			doc.submit()
		foreign = self.profile()
		foreign.company = "Test EQB"
		foreign.classifications[1].account = self.accounts[1]
		with self.assertRaises(frappe.PermissionError):
			foreign.insert()

	def planning_scope(self, extra=()):
		profile = self.profile()
		for code in extra:
			profile.append(
				"classifications",
				{
					"code": code,
					"parent_code": "G" if code == "M" else None,
					"arabic_name": "تجريبي",
					"account": self.accounts[0],
				},
			)
		profile.insert()
		profile.submit()
		return {
			"company": profile.company,
			"fiscal_year": self.year,
			"profile": profile.name,
			"department": self.department(),
			"effective_date": "2096-01-01",
		}

	def proposal(self, scope):
		return frappe.get_doc(
			{
				"doctype": "EQAC Budget Proposal",
				**scope,
				"lines": [{"code": "L", "requested": 100.125, "justification": "Synthetic"}],
			}
		)

	def reviewer(self):
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "reviewer@example.com",
				"first_name": "Reviewer",
				"send_welcome_email": 0,
				"roles": [{"role": "EQAC Budget Reviewer"}],
			}
		).insert()
		self.addCleanup(frappe.set_user, frappe.session.user)
		return user.name

	def test_proposal_validation(self):
		scope = self.planning_scope()
		for change in (
			{"requested": 0},
			{"requested": -1},
			{"requested": 1.0001},
			{"code": "G"},
			{"justification": " "},
		):
			with self.subTest(change=change):
				doc = self.proposal(scope)
				doc.lines[0].update(change)
				with self.assertRaises(frappe.ValidationError):
					doc.validate()
		doc = self.proposal(scope)
		doc.append("lines", {"code": "L", "requested": 1, "justification": "Duplicate"})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()

	def approved_document(self, extra=(), project=None, funding=None):
		scope = self.planning_scope(extra)
		reviewer = self.reviewer()
		if project:
			frappe.get_doc("User", reviewer).add_roles("Projects User")
		proposal = self.proposal(scope)
		proposal.lines[0].project = project
		proposal.lines[0].funding_source = funding
		for code in extra:
			proposal.append("lines", {"code": code, "requested": 10, "justification": "Synthetic"})
		proposal.insert()
		self.assertEqual(float(proposal.total_requested), 100.125 + 10 * len(extra))
		with self.assertRaises(frappe.PermissionError):
			proposal.submit()
		proposal.reload()
		doc = frappe.get_doc(
			{
				"doctype": "EQAC Appropriation",
				**scope,
				"proposal": proposal.name,
				"authority": "Synthetic",
				"legal_reference": "Example",
				"evidence": "/private/files/test.txt",
				"lines": [{"code": "L", "approved": 75.005, "requested": 999}],
			}
		)
		for code in extra:
			doc.append("lines", {"code": code, "approved": 10})
		with self.assertRaises(frappe.ValidationError):
			doc.validate()
		frappe.set_user(reviewer)
		proposal.submit()
		frappe.set_user("Administrator")
		self.assertFalse(frappe.db.exists("EQAC Appropriation", {"proposal": proposal.name}))
		doc.insert()
		self.assertEqual(doc.lines[0].requested, 100.125)
		frappe.set_user(reviewer)
		with self.assertRaisesRegex(frappe.ValidationError, "private approval"):
			doc.submit()
		frappe.set_user("Administrator")
		doc.reload()
		file = frappe.get_doc(
			{
				"doctype": "File",
				"attached_to_doctype": doc.doctype,
				"attached_to_name": doc.name,
				"file_name": "synthetic.txt",
				"is_private": 1,
				"content": "Synthetic approval " + doc.name,
			}
		).insert()
		doc.reload()
		doc.evidence = file.file_url
		doc.save()
		frappe.set_user(reviewer)
		doc.reload().submit()
		self.assertEqual(doc.reload().total_approved, 75.005 + 10 * len(extra))
		self.assertEqual(doc.submitted_proposal, proposal.name)
		return doc, reviewer

	def check_server_pdf(self, row, format_name, *markers):
		if not frappe.flags.eqac_check_pdf:
			return
		import subprocess
		import unicodedata
		from io import BytesIO

		from pypdf import PdfReader

		pdf = frappe.get_print(
			row.doctype, row.name, format_name, as_pdf=True, no_letterhead=1, pdf_generator="wkhtmltopdf"
		)
		reader = PdfReader(BytesIO(pdf))
		self.assertEqual(len(reader.pages), 1)
		box = reader.pages[0].mediabox
		self.assertAlmostEqual(float(box.width), 595, delta=2)
		self.assertAlmostEqual(float(box.height), 842, delta=2)
		text = subprocess.check_output(["pdftotext", "-layout", "-", "-"], input=pdf).decode()
		text = "".join(
			c
			for c in unicodedata.normalize("NFKC", text)
			if not c.isspace() and unicodedata.category(c) != "Cf"
		)
		for marker in (row.name, "نموذجداخليمقترح", *markers):
			self.assertIn(marker, text)
		frappe.flags.eqac_pdf_formats.add(format_name)

	def test_separate_proposal_and_appropriation(self):
		from frappe.www.printview import get_rendered_template

		doc, _ = self.approved_document()
		for row, format_name, expected, excluded in [
			(
				frappe.get_doc("EQAC Budget Proposal", doc.proposal),
				"EQAC Proposed Budget",
				["مشروع الميزانية", "100\u066b125", "Synthetic", "لا يمنح"],
				["75\u066b005"],
			),
			(
				frappe.get_doc(doc.doctype, doc.name),
				"EQAC Annual Appropriation",
				["الاعتماد المالي", "75\u066b005", "100\u066b125", doc.proposal, doc.legal_reference],
				[doc.evidence, "لا يمنح"],
			),
		]:
			html = get_rendered_template(
				row, print_format=frappe.get_doc("Print Format", format_name), no_letterhead=True
			)
			for text in ['dir="rtl"', row.name, "نموذج داخلي مقترح", *expected]:
				self.assertIn(text, html)
			self.check_server_pdf(
				row, format_name, "100\u066b125", "75\u066b005" if row.doctype == doc.doctype else "المطلوب"
			)
			for text in excluded:
				self.assertNotIn(text, html)
		doc.cancel()
		self.assertFalse(doc.reload().submitted_proposal)

	def test_budget_events(self):
		from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, replay

		doc, reviewer = self.approved_document()

		def post(kind, amount, reference, source=None):
			frappe.set_user("Administrator")
			event = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": "L",
					"event_date": "2096-01-01",
					"amount": amount,
					"reason": "Synthetic",
					"event_type": kind,
					"source_event": source,
					"reference": reference,
				}
			).insert()
			frappe.set_user(reviewer)
			event.submit()
			return event.name

		r = post("Reserve", 70, "A")
		with self.assertRaisesRegex(frappe.ValidationError, "Insufficient appropriation"):
			post("Reserve", 6, "B")
		with self.assertRaisesRegex(frappe.ValidationError, "already posted"):
			post("Reserve", 1, "a")
		c = post("Commit", 30, "C", r)
		with self.assertRaisesRegex(frappe.ValidationError, "dependent"):
			post("Reverse", 70, "D", r)
		state = replay(doc, "L", history(doc.name, "L"))
		self.assertEqual((state.balance.available, state.balance.committed), (5005, 30000))
		post("Reverse", 30, "E", c)
		post("Release Reservation", 70, "F", r)
		self.assertEqual(replay(doc, "L", history(doc.name, "L")).balance.available, 75005)
		self.assertEqual(len(history(doc.name, "L")), 4)

	def test_budget_position(self):
		from decimal import Decimal

		from eqac.eqac.report.eqac_budget_position.eqac_budget_position import execute

		doc, reviewer = self.approved_document()
		frappe.set_user("Administrator")
		event = frappe.get_doc(
			{
				"doctype": "EQAC Budget Event",
				"company": doc.company,
				"appropriation": doc.name,
				"code": "L",
				"event_date": "2096-02-01",
				"amount": 12.345,
				"reason": "Synthetic",
				"event_type": "Reserve",
				"reference": "Report test",
			}
		).insert()
		frappe.set_user(reviewer)
		event.submit()
		filters = dict(company=doc.company, fiscal_year=self.year, as_of="2096-01-31")
		self.assertEqual(execute(filters)[1][0]["available"], Decimal("75.005"))
		filters["as_of"] = "2096-02-01"
		result = execute(filters)[1]
		self.assertEqual(len(result), 1)
		self.assertEqual(result[0]["available"], Decimal("62.660"))
		self.assertEqual(result[0]["reserved"], Decimal("12.345"))
		with self.assertRaises(frappe.ValidationError):
			execute({**filters, "company": ["!=", "Test EQB"]})
		from frappe.desk.query_report import run

		report = run("EQAC Budget Position", filters=filters)
		self.assertEqual(report["result"][0]["appropriation"], doc.name)

		comparison = dict(filters, compare_on="2096-01-31")
		tree = run("EQAC Budget Explorer", filters=comparison)["result"]
		self.assertEqual(len(tree), 2)
		for row in tree:
			self.assertEqual(row["prior_available"], Decimal("75.005"))
			self.assertEqual(row["change_available"], Decimal("-12.345"))
		with self.assertRaises(frappe.ValidationError):
			run("EQAC Budget Explorer", filters=dict(filters, compare_on=filters["as_of"]))

	def test_explorer(self):
		from decimal import Decimal
		from unittest.mock import patch

		from frappe.desk.query_report import run

		profile = self.profile()
		profile.classifications[1].parent_code = "SUB"
		profile.append("classifications", dict(code="SUB", arabic_name="فرع", parent_code="G", is_group=1))
		with patch.object(self, "profile", return_value=profile):
			doc, reviewer = self.approved_document(("M", "X"))
		filters = dict(
			company=doc.company, fiscal_year=self.year, as_of="2096-04-01", department=doc.department
		)

		def tree(search=""):
			return run("EQAC Budget Explorer", filters=dict(filters, search_text=search))["result"]

		rows = tree()
		self.assertEqual(
			[(r["code"], r["indent"]) for r in rows], [("G", 0), ("SUB", 1), ("L", 2), ("M", 1), ("X", 0)]
		)
		self.assertEqual(rows[0]["original"], Decimal("85.005"))
		self.assertEqual(sum(r["original"] for r in rows if r["indent"] == 0), Decimal("95.005"))
		self.assertEqual(sum(r["original"] for r in rows if r.get("appropriation")), Decimal("95.005"))
		self.assertEqual(rows[2]["appropriation"], doc.name)
		self.assertEqual(rows[0]["rate"], 0)
		self.assertEqual([r["code"] for r in tree("فرع")], ["G", "SUB", "L"])
		self.assertEqual(tree("بند")[0]["available"], Decimal("75.005"))
		self.assertFalse(tree("missing"))
		frappe.set_user("Guest")
		try:
			with self.assertRaises(frappe.PermissionError):
				tree()
		finally:
			frappe.set_user(reviewer)

	def test_chapter_totals(self):
		from decimal import Decimal

		from frappe.desk.query_report import run

		doc, reviewer = self.approved_document(("M", "X"))
		filters = dict(company=doc.company, fiscal_year=self.year, as_of="2096-01-31")
		result = run("EQAC Chapter Position", filters=filters)["result"]
		rows = {
			row["code"]: row for row in result if isinstance(row, dict) and row.get("profile") == doc.profile
		}
		self.assertEqual(set(rows), {"G", "X"})
		self.assertEqual(rows["G"]["chapter"], "مجموعة")
		self.assertEqual(rows["G"]["original"], Decimal("85.005"))
		self.assertEqual(rows["X"]["chapter"], frappe._("No chapter assigned"))
		self.assertEqual(rows["X"]["available"], 10)
		frappe.set_user("Guest")
		try:
			with self.assertRaises(frappe.PermissionError):
				run("EQAC Chapter Position", filters=filters)
		finally:
			frappe.set_user(reviewer)

	def project(self, company="Test EQA"):
		return frappe.get_doc(
			dict(
				doctype="Project",
				project_name="Training " + company,
				company=company,
				status="Open",
				is_active="Yes",
			)
		).insert()

	def test_project_scope(self):
		proposal = self.proposal(self.planning_scope())
		proposal.lines[0].project = self.project("Test EQB").name
		with self.assertRaisesRegex(frappe.ValidationError, "active project"):
			proposal.validate()
		project = self.project()
		proposal.lines[0].project = project.name
		project.db_set("is_active", "No")
		with self.assertRaisesRegex(frappe.ValidationError, "active project"):
			proposal.validate()

	def attach_evidence(self, row):
		frappe.set_user("Administrator")
		file = frappe.get_doc(
			dict(
				doctype="File",
				attached_to_doctype=row.doctype,
				attached_to_name=row.name,
				file_name="synthetic.txt",
				is_private=1,
				content="Evidence " + row.name,
			)
		).insert()
		row.reload()
		row.evidence = file.file_url
		row.save()
		return row

	def later_year(self):
		if not frappe.db.exists("Fiscal Year", "EQAC Test 2097"):
			frappe.get_doc(
				dict(
					doctype="Fiscal Year",
					year="EQAC Test 2097",
					year_start_date="2097-01-01",
					year_end_date="2097-12-31",
				)
			).insert()
		return "EQAC Test 2097"

	def projects_approver(self):
		self.addCleanup(frappe.set_user, frappe.session.user)
		return frappe.get_doc(
			dict(
				doctype="User",
				email="projects@example.com",
				first_name="Projects",
				send_welcome_email=0,
				roles=[{"role": "EQAC Budget Reviewer"}, {"role": "Projects User"}],
			)
		).insert()

	def project_budget(self, project, approver, schedule, total=130, submit=True):
		frappe.set_user("Administrator")
		row = frappe.get_doc(
			dict(
				doctype="EQAC Project Budget",
				company="Test EQA",
				project=project,
				total_cost=total,
				authority="Synthetic",
				legal_reference="Example",
				evidence="/private/files/test.txt",
				schedule=[dict(fiscal_year=year, planned=value) for year, value in schedule],
			)
		)
		if not submit:
			return row
		self.attach_evidence(row.insert())
		frappe.set_user(approver.name)
		try:
			row.reload().submit()
			return row
		finally:
			frappe.set_user("Administrator")

	def test_multiyear_project(self):
		from decimal import Decimal

		from frappe.desk.query_report import run

		project = self.project().name
		later = self.later_year()
		approver = self.projects_approver()

		def budget(schedule, total=130, submit=True):
			return self.project_budget(project, approver, schedule, total, submit)

		for schedule, total, message in (
			([(self.year, 10), (self.year, 10)], 130, "once"),
			([(self.year, 100), (later, 31)], 130, "exceed the approved total"),
		):
			with self.assertRaisesRegex(frappe.ValidationError, message):
				budget(schedule, total, submit=False).validate()
		first = budget([(later, 130)])
		# The year of the new appropriation has no ceiling.
		with self.assertRaisesRegex(frappe.ValidationError, "multi-year schedule"):
			self.approved_document(project=project)
		frappe.set_user("Administrator")
		appropriation = frappe.get_last_doc("EQAC Appropriation", {"docstatus": 0, "company": "Test EQA"})
		reviewer = "reviewer@example.com"
		frappe.set_user(approver.name)
		first.reload().cancel()
		second = budget([(self.year, 50), (later, 50)])
		frappe.set_user(reviewer)
		with self.assertRaisesRegex(frappe.ValidationError, "multi-year schedule"):
			appropriation.reload().submit()
		frappe.set_user(approver.name)
		second.reload().cancel()
		frappe.set_user(reviewer)
		appropriation.reload().submit()
		# Existing appropriations must fit a budget submitted afterwards.
		with self.assertRaisesRegex(frappe.ValidationError, "multi-year schedule"):
			budget([(self.year, 50), (later, 50)])
		third = budget([(self.year, 80), (later, 50)])

		def supplementary(value):
			frappe.set_user("Administrator")
			event = frappe.get_doc(
				dict(
					doctype="EQAC Budget Event",
					company="Test EQA",
					appropriation=appropriation.name,
					code="L",
					event_date="2096-02-01",
					amount=value,
					reason="Synthetic",
					event_type="Supplementary Appropriation",
					reference=frappe.generate_hash(length=12),
					authority="Synthetic",
					evidence="/private/files/test.txt",
				)
			).insert()
			self.attach_evidence(event)
			frappe.set_user(reviewer)
			event.reload().submit()

		with self.assertRaisesRegex(frappe.ValidationError, "multi-year schedule"):
			supplementary(5)
		supplementary(4.995)
		frappe.set_user(approver.name)
		with self.assertRaisesRegex(frappe.ValidationError, "not supported"):
			third.reload().cancel()
		frappe.set_user("Administrator")
		filters = dict(company="Test EQA", fiscal_year=self.year, as_of="2096-03-01")
		row = run("EQAC Multiyear Projects", filters=filters)["result"][0]
		expected = dict(
			total_cost=130, appropriated=80, current_year=80, future=50, unappropriated=50, paid=0
		)
		self.assertEqual({key: row[key] for key in expected}, {k: Decimal(v) for k, v in expected.items()})
		row = run("EQAC Multiyear Projects", filters=dict(filters, fiscal_year=later, as_of="2097-03-01"))
		self.assertEqual(
			(row["result"][0]["current_year"], row["result"][0]["future"], row["result"][0]["appropriated"]),
			(0, 0, 80),
		)
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			run("EQAC Multiyear Projects", filters=filters)

	def test_attributed_lines(self):
		from decimal import Decimal

		from frappe.desk.query_report import run

		project = self.project().name
		doc, _reviewer = self.approved_document(("M",), project=project, funding=" Fund A ")
		self.assertEqual(doc.lines[0].project, project)
		self.assertEqual(doc.lines[0].funding_source, "Fund A")
		filters = dict(
			company=doc.company,
			fiscal_year=self.year,
			as_of="2096-03-01",
			project=project,
			funding_source="Fund A",
		)
		for report in ("EQAC Budget Position", "EQAC Chapter Position", "EQAC Budget Explorer"):
			with self.subTest(report=report):
				self.assertEqual(run(report, filters=filters)["result"][0]["original"], Decimal("75.005"))
				self.assertFalse(run(report, filters=dict(filters, funding_source="Fund B"))["result"])
				self.assertFalse(run(report, filters=dict(filters, project="nonexistent"))["result"])
		for kind, message in [
			("Transfer Out", "preserve the approved"),
			("Financial Authorization", "Funding source differs"),
		]:
			event = frappe.get_doc(
				dict(
					doctype="EQAC Budget Event",
					company=doc.company,
					appropriation=doc.name,
					code="L",
					target_code="M",
					event_type=kind,
					event_date="2096-02-01",
					reference="Synthetic",
					reason="Synthetic",
					amount=1,
					funding_source="Fund B",
				)
			)
			with self.assertRaisesRegex(frappe.ValidationError, message):
				event.validate()

	def test_authorization_and_funding(self):
		from eqac.eqac.report.eqac_budget_position.eqac_budget_position import execute

		doc, reviewer = self.approved_document()

		def record(kind, reference, value, source=None, date="2096-01-01", funding="Synthetic"):
			frappe.set_user("Administrator")
			row = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": "L",
					"event_date": date,
					"amount": value,
					"reason": "Synthetic",
					"event_type": kind,
					"reference": reference,
					"authority": "Test",
					"source_event": source,
					"funding_source": funding,
					"evidence": "/private/files/test.txt",
					"valid_until": "2096-06-30" if not source else None,
				}
			).insert()
			file = frappe.get_doc(
				{
					"doctype": "File",
					"attached_to_doctype": row.doctype,
					"attached_to_name": row.name,
					"file_name": "synthetic.txt",
					"is_private": 1,
					"content": "Evidence " + row.name,
				}
			).insert()
			row.reload()
			row.evidence = file.file_url
			row.save()
			frappe.set_user(reviewer)
			row.reload().submit()
			return row.name

		source = record("Financial Authorization", "A1", 60)
		record("Funding Release", "F1", 25, source)
		with self.assertRaisesRegex(frappe.ValidationError, "remaining source"):
			record("Funding Release", "F2", 36, source)
		with self.assertRaisesRegex(frappe.ValidationError, "valid authorization"):
			record("Funding Release", "F3", 5, source, date="2096-07-01")
		with self.assertRaisesRegex(frappe.ValidationError, "valid authorization"):
			record("Funding Release", "F4", 5, source, funding="Other")
		record("Funding Release", "F5", 15, source, date="2096-06-30")
		result = execute(dict(company=doc.company, fiscal_year=self.year, as_of="2096-06-30"))[1][0]
		self.assertEqual(result["authorized"], 60)
		self.assertEqual(result["released"], 40)
		self.assertEqual(float(result["available"]), 75.005)

	def test_adjustments(self):
		from decimal import Decimal

		from eqac.eqac.report.eqac_budget_position.eqac_budget_position import execute

		doc, reviewer = self.approved_document(("M", "X"))

		def post(kind, value, code="L", target=None, source=None):
			frappe.set_user("Administrator")
			event = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": code,
					"event_date": "2096-02-01",
					"amount": value,
					"reason": "Synthetic",
					"event_type": kind,
					"reference": frappe.generate_hash(length=12),
					"authority": "Synthetic",
					"target_code": target,
					"source_event": source,
					"evidence": "/private/files/test.txt",
				}
			).insert()
			file = frappe.get_doc(
				{
					"doctype": "File",
					"attached_to_doctype": event.doctype,
					"attached_to_name": event.name,
					"file_name": "synthetic.txt",
					"is_private": 1,
					"content": "Evidence " + event.name,
				}
			).insert()
			event.reload()
			event.evidence = file.file_url
			event.save()
			frappe.set_user(reviewer)
			event.reload().submit()
			return event.name

		def balances():
			rows = execute(dict(company=doc.company, fiscal_year=self.year, as_of="2096-02-01"))[1]
			return {row["code"]: row["available"] for row in rows}

		with self.assertRaisesRegex(frappe.ValidationError, "Cross-chapter"):
			post("Transfer Out", 1, target="X")
		with self.assertRaisesRegex(frappe.ValidationError, "insufficient"):
			post("Transfer Out", 76, target="M")
		t = post("Transfer Out", 20, target="M")
		self.assertEqual(balances(), {"L": Decimal("55.005"), "M": 30, "X": 10})
		r = post("Reserve", 25, "M")
		with self.assertRaisesRegex(frappe.ValidationError, "insufficient"):
			post("Reverse", 20, source=t)
		post("Reverse", 25, "M", source=r)
		post("Reverse", 20, source=t)
		self.assertEqual(balances(), {"L": Decimal("75.005"), "M": 10, "X": 10})
		post("Supplementary Appropriation", 11)
		self.assertEqual(balances()["L"], Decimal("86.005"))

	def test_purchase_order_matching(self):
		self.purchase_order_matching()

	def test_project_order_matching(self):
		self.purchase_order_matching(self.project().name)

	def purchase_order_matching(self, project=None):
		if not frappe.get_meta("Purchase Order Item").has_field("custom_eqac_commitment"):
			self.skipTest("Run install_purchase_links on the disposable site first")
		doc, reviewer = self.approved_document(project=project)

		def post(kind, source=None):
			frappe.set_user("Administrator")
			event = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": "L",
					"event_date": "2096-02-01",
					"amount": 25,
					"reason": "Synthetic",
					"event_type": kind,
					"reference": kind,
					"source_event": source,
				}
			).insert()
			frappe.set_user(reviewer)
			event.submit()
			frappe.set_user("Administrator")
			return event.name

		reservation = post("Reserve")
		commitment = post("Commit", reservation)
		supplier = self.synthetic_supplier()
		item = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": "EQAC Service",
				"item_name": "EQAC Service",
				"is_stock_item": 0,
				"stock_uom": "Nos",
				"item_group": "All Item Groups",
			}
		).insert()

		def order(amount, selected=project):
			po = frappe.new_doc("Purchase Order")
			po.update(
				{
					"supplier": supplier.name,
					"company": doc.company,
					"currency": "LYD",
					"transaction_date": "2096-02-01",
					"schedule_date": "2096-02-10",
				}
			)
			po.append(
				"items",
				{
					"item_code": item.name,
					"qty": 1,
					"rate": amount,
					"schedule_date": po.schedule_date,
					"custom_eqac_commitment": commitment,
					"project": selected,
				},
			)
			po.set_missing_values()
			po.insert()
			return po

		if project:
			with self.assertRaisesRegex(frappe.ValidationError, "Order project differs"):
				order(25, None).submit()
		with self.assertRaisesRegex(frappe.ValidationError, "remaining commitment"):
			order(27).submit()
		po = order(25)
		po.submit()
		with self.assertRaisesRegex(frappe.ValidationError, "already uses"):
			order(25).submit()
		with self.assertRaisesRegex(frappe.ValidationError, "already uses"):
			post("Release Commitment", commitment)
		frappe.set_user("Administrator")
		from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_invoice

		from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, replay

		invoice = make_purchase_invoice(po.name)
		invoice.posting_date = invoice.due_date = "2096-02-01"
		invoice.set_posting_time = 1
		invoice.bill_date = invoice.posting_date
		invoice.set("payment_schedule", [])
		invoice.insert()
		if project:
			from eqac.public_finance.accounting import recognize_invoice

			self.assertEqual(invoice.items[0].project, project)
			invoice.items[0].project = None
			with self.assertRaisesRegex(frappe.ValidationError, "Invoice project differs"):
				recognize_invoice(invoice)
			invoice.items[0].project = project
		invoice.submit()
		state = replay(doc, "L", history(doc.name, "L"))
		self.assertEqual((state.balance.committed, state.balance.unpaid), (0, 25000))
		self.assertTrue(frappe.db.exists("GL Entry", {"voucher_no": invoice.name}))
		if project:
			self.assertTrue(frappe.db.exists("GL Entry", {"voucher_no": invoice.name, "project": project}))
			return
		from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

		preparer = (
			frappe.get_doc(
				{
					"doctype": "User",
					"email": "order-draft@example.com",
					"first_name": "Order",
					"send_welcome_email": 0,
					"roles": [{"role": "EQAC Finance Preparer"}],
				}
			)
			.insert()
			.name
		)

		def approval(kind, source=None):
			frappe.set_user(preparer)
			row = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": "L",
					"event_date": "2096-02-01",
					"amount": 25,
					"reason": "Synthetic",
					"event_type": kind,
					"reference": kind,
					"authority": "Test",
					"source_event": source,
					"funding_source": "Test",
					"evidence": "/private/files/test.txt",
					"valid_until": "2096-06-30",
				}
			).insert()
			frappe.set_user("Administrator")
			file = frappe.get_doc(
				{
					"doctype": "File",
					"attached_to_doctype": row.doctype,
					"attached_to_name": row.name,
					"file_name": "synthetic.txt",
					"is_private": 1,
					"content": "Evidence " + row.name,
				}
			).insert()
			row.reload()
			row.evidence = file.file_url
			row.save()
			frappe.set_user(reviewer)
			row.reload().submit()
			frappe.set_user("Administrator")
			return row.name

		recognized = history(doc.name, "L")[-1].name
		auth = approval("Financial Authorization")
		approval("Funding Release", auth)
		order_id = approval("Payment Order", recognized)
		cash = frappe.db.get_value("Account", {"company": doc.company, "account_type": "Cash", "is_group": 0})

		def make_payment(amount, approved=True):
			payment = get_payment_entry(invoice.doctype, invoice.name, bank_account=cash)
			payment.posting_date = payment.reference_date = "2096-02-01"
			payment.reference_no = "TEST"
			payment.paid_amount = payment.received_amount = amount
			payment.references[0].allocated_amount = amount
			if approved:
				payment.references[0].custom_eqac_order = order_id
			payment.insert()
			return payment

		invalid = make_payment(25, approved=False)
		frappe.db.savepoint("payment_boundary")
		with self.assertRaisesRegex(frappe.ValidationError, "approved payment orders"):
			invalid.submit()
		frappe.db.rollback(save_point="payment_boundary")
		self.assertEqual(invalid.reload().docstatus, 0)
		self.assertFalse(frappe.db.exists("GL Entry", {"voucher_no": invalid.name}))
		first = make_payment(10)
		first.submit()
		second = make_payment(15)
		second.submit()
		state = replay(doc, "L", history(doc.name, "L"))
		self.assertEqual(
			(state.balance.disbursed, state.balance.unpaid, state.balance.ordered), (25000, 0, 0)
		)
		self.assertEqual(state.balance.available, 50005)
		second.cancel()
		first.reload().cancel()
		post("Reverse", order_id)
		invoice.reload()
		invoice.cancel()
		state = replay(doc, "L", history(doc.name, "L"))
		self.assertEqual((state.balance.committed, state.balance.unpaid), (25000, 0))
		po.reload().cancel()
		self.assertEqual(po.reload().docstatus, 2)
		post("Release Commitment", commitment)

	def test_revenue_receipts(self):
		if not frappe.db.exists("Party Type", "Customer"):
			frappe.get_doc(
				{"doctype": "Party Type", "party_type": "Customer", "account_type": "Receivable"}
			).insert()
		for dt, fieldname, name in [
			("Customer Group", "customer_group_name", "All Customer Groups"),
			("Territory", "territory_name", "All Territories"),
		]:
			if not frappe.db.exists(dt, name):
				frappe.get_doc({"doctype": dt, fieldname: name, "is_group": 1}).insert()
		frappe.get_doc(
			{
				"doctype": "Customer Group",
				"customer_group_name": "Test Payers",
				"parent_customer_group": "All Customer Groups",
			}
		).insert()
		frappe.get_doc(
			{"doctype": "Territory", "territory_name": "Test Region", "parent_territory": "All Territories"}
		).insert()
		customer = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": "Synthetic Payer",
				"customer_type": "Company",
				"customer_group": "Test Payers",
				"territory": "Test Region",
			}
		).insert()
		reviewer = (
			frappe.get_doc(
				{
					"doctype": "User",
					"email": "revenues@example.com",
					"first_name": "Revenue",
					"send_welcome_email": 0,
					"roles": [{"role": "EQAC Revenue Reviewer"}, {"role": "Accounts Manager"}],
				}
			)
			.insert()
			.name
		)
		self.addCleanup(frappe.set_user, frappe.session.user)
		scope = dict(company="Test EQA", customer=customer.name, fiscal_year=self.year)

		def account(**filters):
			return frappe.db.get_value("Account", {"company": "Test EQA", "is_group": 0, **filters})

		assessment = frappe.get_doc(
			{
				"doctype": "EQAC Revenue Assessment",
				**scope,
				"income_account": account(root_type="Income"),
				"assessment_date": "2096-01-01",
				"due_date": "2096-04-01",
				"assessed": 80,
				"revenue_code": "TEST",
				"legal_reference": "Synthetic",
			}
		).insert()
		frappe.set_user(reviewer)
		assessment.submit()

		frappe.set_user("Administrator")
		bank = frappe.get_doc({"doctype": "Bank", "bank_name": "Synthetic Banking"}).insert()
		ledger = account(account_type="Bank")
		if not ledger:
			parent = frappe.db.get_value(
				"Account", {"company": "Test EQA", "is_group": 1, "root_type": "Asset"}
			)
			ledger = (
				frappe.get_doc(
					{
						"doctype": "Account",
						"company": "Test EQA",
						"account_name": "Synthetic Bank",
						"account_type": "Bank",
						"parent_account": parent,
						"account_currency": "LYD",
					}
				)
				.insert()
				.name
			)
		bank_account = frappe.get_doc(
			{
				"doctype": "Bank Account",
				"bank": bank.name,
				"account_name": "Revenue Bank",
				"company": "Test EQA",
				"account": ledger,
				"is_company_account": 1,
			}
		).insert()

		def receive(amount, destination=None):
			frappe.set_user("Administrator")
			payment = frappe.get_doc(
				{
					"doctype": "Payment Entry",
					"payment_type": "Receive",
					"company": "Test EQA",
					"party_type": "Customer",
					"party": customer.name,
					"posting_date": "2096-02-01",
					"paid_from": account(account_type="Receivable"),
					"paid_to": destination or account(account_type="Cash"),
					"paid_amount": amount,
					"received_amount": amount,
					"source_exchange_rate": 1,
					"target_exchange_rate": 1,
					"reference_no": "Test",
					"reference_date": "2096-02-01",
				}
			)
			payment.set_missing_values()
			payment.insert().submit()
			return payment.name

		from frappe.www.printview import get_rendered_template

		def check_print(row, status):
			html = get_rendered_template(
				row,
				print_format=frappe.get_doc("Print Format", "EQAC Collection Receipt"),
				no_letterhead=True,
				settings={"allow_print_for_draft": 1, "allow_print_for_cancelled": 1},
			)
			for text in ('dir="rtl"', status, "نموذج داخلي مقترح", row.payment_entry, row.name, "\u066b000"):
				self.assertIn(text, html)

		def receipt(payment, number):
			frappe.set_user("Administrator")
			row = frappe.get_doc(
				{
					"doctype": "EQAC Revenue Receipt",
					**scope,
					"assessment": assessment.name,
					"location": "Test",
					"receipt_number": number,
					"payment_entry": payment,
				}
			).insert()
			frappe.set_user(reviewer)
			if number == "R1":
				check_print(frappe.get_doc(row.doctype, row.name), "مسودة")
			row.submit()
			return row

		payment = receive(30, ledger)
		first = receipt(payment, "R1")
		check_print(first, "معتمد")
		self.check_server_pdf(
			first, "EQAC Collection Receipt", "معتمد", first.payment_entry, first.assessment, "30\u066b000"
		)
		frappe.set_user("Guest")
		try:
			with self.assertRaises(frappe.PermissionError):
				get_rendered_template(first, no_letterhead=True)
		finally:
			frappe.set_user(reviewer)
		self.assertEqual(first.reload().collected, 30)
		with self.assertRaisesRegex(frappe.ValidationError, "already recorded"):
			receipt(payment, "R2")
		with self.assertRaisesRegex(frappe.ValidationError, "exceeds"):
			receipt(receive(51), "R3")
		second = receipt(receive(50), "R4")
		second.cancel()
		check_print(second, "ملغى")
		with self.assertRaises(frappe.PermissionError):
			get_rendered_template(second, settings={"allow_print_for_cancelled": 0})
		self.assertTrue(second.reload().number_key)
		self.assertFalse(second.payment_key)
		with self.assertRaises(frappe.UniqueValidationError):
			receipt(receive(20), "r4")

		from frappe.desk.query_report import run

		from eqac.eqac.report.eqac_revenue_reconciliation.eqac_revenue_reconciliation import execute

		filters = dict(company="Test EQA", fiscal_year=self.year, as_of="2096-01-31")
		row = execute(filters)[1][0]
		self.assertEqual((row["collected"], row["remaining"], row["overdue"]), (0, 80, 0))
		filters["as_of"] = "2096-04-01"
		row = execute(filters)[1][0]
		self.assertEqual(
			(row["collected"], row["cancelled"], row["remaining"], row["overdue"]), (30, 50, 50, 0)
		)
		filters["as_of"] = "2096-04-02"
		report = run("EQAC Revenue Reconciliation", filters=filters)
		self.assertEqual(report["result"][0]["overdue"], 50)
		self.assertFalse(execute({**filters, "revenue_code": "OTHER"})[1])
		frappe.set_user("Administrator")
		with_bank = {**filters, "include_bank": 1}
		self.assertEqual(execute(with_bank)[1][0]["unmatched"], 30)
		transactions = []
		for day, value in [("2096-02-11", 10), ("2096-02-19", 20)]:
			transaction = frappe.get_doc(
				{
					"doctype": "Bank Transaction",
					"bank_account": bank_account.name,
					"date": day,
					"company": "Test EQA",
					"currency": "LYD",
					"deposit": value,
					"description": "Synthetic deposit",
					"payment_entries": [
						{"payment_document": "Payment Entry", "payment_entry": payment, "allocated_amount": 0}
					],
				}
			).insert()
			transaction.submit()
			transactions.append(transaction)
		partial = execute({**with_bank, "as_of": "2096-02-15"})[1][0]
		self.assertEqual((partial["deposited"], partial["unmatched"]), (10, 20))
		self.assertEqual(execute(with_bank)[1][0]["deposited"], 30)
		transactions[-1].reload().cancel()
		self.assertEqual(execute(with_bank)[1][0]["deposited"], 10)
		frappe.set_user(reviewer)
		with self.assertRaises(frappe.ValidationError):
			execute({**filters, "company": ["!=", "Test EQB"]})
		frappe.set_user("Administrator")
		frappe.get_doc(
			{
				"doctype": "User Permission",
				"user": reviewer,
				"allow": "Company",
				"for_value": "Test EQB",
				"apply_to_all_doctypes": 1,
			}
		).insert()
		frappe.set_user(reviewer)
		self.assertFalse(execute(filters)[1])
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			execute(filters)

	def synthetic_supplier(self):
		for dt, key, name in [
			("Item Group", "item_group_name", "All Item Groups"),
			("Supplier Group", "supplier_group_name", "All Supplier Groups"),
		]:
			if not frappe.db.exists(dt, name):
				frappe.get_doc({"doctype": dt, key: name, "is_group": 1}).insert()
		if not frappe.db.exists("Party Type", "Supplier"):
			frappe.get_doc(
				{"doctype": "Party Type", "party_type": "Supplier", "account_type": "Payable"}
			).insert()
		if not frappe.db.exists("UOM", "Nos"):
			frappe.get_doc({"doctype": "UOM", "uom_name": "Nos"}).insert()
		group = frappe.get_doc(
			{
				"doctype": "Supplier Group",
				"supplier_group_name": "Synthetic Suppliers",
				"parent_supplier_group": "All Supplier Groups",
			}
		).insert()
		supplier = frappe.get_doc(
			{
				"doctype": "Supplier",
				"supplier_name": "Synthetic Supplier",
				"supplier_group": group.name,
				"supplier_type": "Company",
				"country": "Libya",
			}
		).insert()
		return supplier

	def test_treasury_exposure(self):
		from decimal import Decimal

		from eqac.eqac.report.eqac_treasury_exposure.eqac_treasury_exposure import execute, outstanding

		self.assertEqual(
			outstanding(
				"Employee Advance", frappe._dict(paid_amount=100, claimed_amount=55.125, return_amount=10)
			),
			Decimal("34.875"),
		)
		supplier = self.synthetic_supplier()
		company = "Test EQA"
		bank = frappe.get_doc({"doctype": "Bank", "bank_name": "Treasury Bank"}).insert()
		account = frappe.db.get_value("Account", {"company": company, "account_type": "Bank", "is_group": 0})
		if not account:
			parent = frappe.db.get_value("Account", {"company": company, "is_group": 1, "root_type": "Asset"})
			account = (
				frappe.get_doc(
					{
						"doctype": "Account",
						"account_name": "Guarantee Bank",
						"company": company,
						"account_type": "Bank",
						"parent_account": parent,
						"account_currency": "LYD",
					}
				)
				.insert()
				.name
			)
		guarantee = frappe.get_doc(
			{
				"doctype": "Bank Guarantee",
				"supplier": supplier.name,
				"bg_type": "Providing",
				"amount": 50,
				"start_date": "2096-01-01",
				"end_date": "2096-03-31",
				"validity": 90,
				"bank": bank.name,
				"bank_guarantee_number": "T001",
				"name_of_beneficiary": "Synthetic",
				"account": account,
			}
		).insert()
		guarantee.submit()
		reviewer = (
			frappe.get_doc(
				{
					"doctype": "User",
					"email": "treasury@example.com",
					"first_name": "Treasury",
					"send_welcome_email": 0,
					"roles": [{"role": "EQAC Treasury Reviewer"}, {"role": "Accounts Manager"}],
				}
			)
			.insert()
			.name
		)
		self.addCleanup(frappe.set_user, frappe.session.user)

		def record(instrument, source, **overrides):
			frappe.set_user("Administrator")
			data = dict(
				doctype="EQAC Treasury Record",
				company=company,
				instrument=instrument,
				reference_type=source.doctype,
				reference_name=source.name,
				legal_reference="Synthetic",
				review_date="2096-02-15",
			)
			data.update(overrides)
			doc = frappe.get_doc(data).insert()
			frappe.set_user(reviewer)
			doc.submit()
			return doc

		with self.assertRaises(frappe.ValidationError):
			record("Tender Guarantee", guarantee, company="Test EQB")
		with self.assertRaises(frappe.ValidationError):
			record("Tender Guarantee", guarantee, review_date="2096-04-01")
		record("Tender Guarantee", guarantee)
		shown = execute({"company": company})[1]
		self.assertEqual(len(shown), 1)
		self.assertIsNone(shown[0]["outstanding"])
		self.assertEqual(shown[0]["amount"], 50)
		frappe.set_user("Administrator")
		payment = frappe.get_doc(
			{
				"doctype": "Payment Entry",
				"payment_type": "Pay",
				"company": company,
				"party_type": "Supplier",
				"party": supplier.name,
				"posting_date": "2096-02-01",
				"paid_from": frappe.db.get_value(
					"Account", {"company": company, "is_group": 0, "account_type": "Cash"}
				),
				"paid_to": frappe.db.get_value(
					"Account", {"company": company, "is_group": 0, "account_type": "Payable"}
				),
				"paid_amount": 40,
				"received_amount": 40,
				"source_exchange_rate": 1,
				"target_exchange_rate": 1,
				"reference_no": "Test",
				"reference_date": "2096-02-01",
			}
		)
		payment.set_missing_values()
		payment.insert().submit()
		record("Supplier Advance", payment)
		rows = execute({"company": company, "instrument": "Supplier Advance"})[1]
		self.assertEqual(len(rows), 1)
		self.assertEqual(rows[0]["outstanding"], 40)
		if "hrms" in frappe.get_installed_apps():
			self.check_employee_advance(reviewer)

	def check_employee_advance(self, reviewer):
		from hrms.hr.doctype.employee_advance.employee_advance import make_return_entry
		from hrms.overrides.employee_payment_entry import get_payment_entry_for_employee

		from eqac.eqac.report.eqac_treasury_exposure.eqac_treasury_exposure import execute

		frappe.set_user("Administrator")
		company = "Test EQA"
		if not frappe.db.exists("Party Type", "Employee"):
			frappe.get_doc(
				{"doctype": "Party Type", "party_type": "Employee", "account_type": "Receivable"}
			).insert()
		if not frappe.db.exists("Gender", "Female"):
			frappe.get_doc({"doctype": "Gender", "gender": "Female"}).insert()
		employee = frappe.get_doc(
			{
				"doctype": "Employee",
				"naming_series": "HR-EMP-",
				"first_name": "Synthetic",
				"gender": "Female",
				"status": "Active",
				"date_of_birth": "1990-01-01",
				"date_of_joining": "2020-01-01",
				"company": company,
				"salary_currency": "LYD",
			}
		).insert()
		account = frappe.db.get_value(
			"Account", {"company": company, "account_type": "Receivable", "is_group": 0}
		)
		cash = frappe.db.get_value("Account", {"company": company, "account_type": "Cash", "is_group": 0})
		advance = frappe.get_doc(
			{
				"doctype": "Employee Advance",
				"company": company,
				"currency": "LYD",
				"employee": employee.name,
				"advance_amount": 100,
				"advance_account": account,
				"exchange_rate": 1,
				"purpose": "Synthetic",
				"posting_date": "2096-02-01",
			}
		).insert()
		advance.submit()
		pe = get_payment_entry_for_employee(advance.doctype, advance.name, bank_account=cash)
		pe.reference_no = "Test"
		pe.posting_date = pe.reference_date = "2096-02-01"
		pe.insert().submit()
		self.assertEqual(advance.reload().paid_amount, 100)
		frappe.get_doc("User", reviewer).add_roles("Expense Approver")
		frappe.set_user(reviewer)
		record = frappe.get_doc(
			{
				"doctype": "EQAC Treasury Record",
				"company": company,
				"reference_type": "Employee Advance",
				"reference_name": advance.name,
				"instrument": "Employee Advance",
				"review_date": "2096-03-01",
				"legal_reference": "Synthetic",
			}
		).insert()
		frappe.set_user("Administrator")
		record.reload().submit()
		filters = {"company": company, "instrument": "Employee Advance"}
		self.assertEqual(execute(filters)[1][0]["outstanding"], 100)
		for amount, remaining in [(35, 65), (65, 0)]:
			je = frappe.get_doc(
				make_return_entry(
					employee.name, company, advance.name, amount, account, "LYD", bank_account=cash
				)
			)
			je.posting_date = "2096-02-15"
			je.insert().submit()
			self.assertEqual(execute(filters)[1][0]["outstanding"], remaining)

	def test_native_hooks_disabled(self):
		from eqac.public_finance.accounting import (
			post_payment,
			protect_allocations,
			recognize_invoice,
			reverse_voucher,
		)
		from eqac.public_finance.procurement import check_order

		previous = frappe.conf.get("eqac_native_posting")
		try:
			for flag in (None, 0):
				frappe.conf.eqac_native_posting = flag
				for hook in (
					post_payment,
					protect_allocations,
					recognize_invoice,
					reverse_voucher,
					check_order,
				):
					self.assertIsNone(hook(object()))
		finally:
			frappe.conf.eqac_native_posting = previous
