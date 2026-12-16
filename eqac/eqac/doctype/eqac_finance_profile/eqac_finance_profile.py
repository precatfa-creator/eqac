import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class ProfilePublicationConflict(frappe.ValidationError):
	pass


class EQACFinanceProfile(Document):
	def validate(self):
		self.version_code = (self.version_code or "").strip()
		year = frappe.get_doc("Fiscal Year", self.fiscal_year)
		if year.disabled or (year.companies and self.company not in {r.company for r in year.companies}):
			frappe.throw(_("Select an active fiscal year for this company."))
		if not (
			self.effective_from
			and self.effective_to
			and year.year_start_date
			<= getdate(self.effective_from)
			<= getdate(self.effective_to)
			<= year.year_end_date
		):
			frappe.throw(_("Effective dates must be ordered and within the fiscal year."))
		if not (self.version_code or "").strip() or not (self.legal_reference or "").strip():
			frappe.throw(_("Enter a classification version and source reference."))

		nodes = {}
		parents = set()
		accounts = set()
		for row in self.classifications:
			row.code = (row.code or "").strip()
			row.parent_code = (row.parent_code or "").strip()
			if not row.code or row.code in nodes or not (row.arabic_name or "").strip():
				frappe.throw(_("Each row needs a unique code and Arabic name."))
			nodes[row.code] = row
			if row.parent_code:
				parents.add(row.parent_code)
			if bool(row.is_group) == bool(row.account):
				frappe.throw(_("Only leaf rows must have an account."))
			if row.account:
				accounts.add(row.account)

		if not accounts or parents != {code for code, row in nodes.items() if row.is_group}:
			frappe.throw(_("Every parent must be a group and every group must have children."))

		visited = set()
		for code in nodes:
			path = set()
			while code and code not in visited:
				if code in path:
					frappe.throw(_("Circular classification hierarchy."))
				path.add(code)
				code = nodes[code].parent_code
			visited.update(path)

		pairs = set()
		departments = set()
		for row in self.department_mappings:
			row.code = (row.code or "").strip()
			if row.code not in nodes or nodes[row.code].is_group:
				frappe.throw(_("Department mappings require a leaf classification code."))
			key = (row.code, row.department)
			if key in pairs:
				frappe.throw(_("Only one account per classification and department is allowed."))
			pairs.add(key)
			departments.add(row.department)
			accounts.add(row.account)

		if departments:
			valid_departments = frappe.get_all(
				"Department",
				filters={
					"company": self.company,
					"disabled": 0,
					"is_group": 0,
					"name": ["in", list(departments)],
				},
				pluck="name",
			)
			if departments != set(valid_departments):
				frappe.throw(_("Choose active non-group departments belonging to the profile company."))

		valid = frappe.get_all(
			"Account",
			filters={"company": self.company, "disabled": 0, "is_group": 0, "name": ["in", list(accounts)]},
			pluck="name",
		)
		if accounts != set(valid):
			frappe.throw(_("Choose active ledger accounts belonging to the profile company."))

	def before_submit(self):
		try:
			self._check_publication()
		except frappe.QueryDeadlockError:
			# Leave rollback to the request boundary. Never retry part of a transaction.
			frappe.throw(
				_("Another profile is being submitted. Reload the draft and try again."),
				ProfilePublicationConflict,
			)

	def _check_publication(self):
		# Serialize publication even when there is no previous profile to lock.
		# Both lookups need current reads under MariaDB REPEATABLE READ.
		frappe.db.get_value("Company", self.company, "name", for_update=True)
		# A table scan can lock a competing draft already held by Frappe's save.
		# Constrain current reads to the submitted slice of the index.
		table = frappe.qb.DocType(self.doctype)
		query = frappe.qb.from_(table)
		if frappe.db.db_type == "mariadb":
			query = query.force_index("eqac_profile_scope")
		conflicts = (
			query.select(table.name, (table.version_code == self.version_code).as_("same_version"))
			.where(
				(table.company == self.company)
				& (table.fiscal_year == self.fiscal_year)
				& (table.docstatus == 1)
				& (
					(table.version_code == self.version_code)
					| (
						(table.effective_from <= self.effective_to)
						& (table.effective_to >= self.effective_from)
					)
				)
			)
			.for_update()
			.run(as_dict=True)
		)
		if any(row.same_version for row in conflicts):
			frappe.throw(_("This classification version is already submitted for this company and year."))
		if conflicts:
			frappe.throw(_("A submitted profile already covers part of this period."))


def on_doctype_update():
	frappe.db.add_index("EQAC Finance Profile", ["company", "fiscal_year", "docstatus"], "eqac_profile_scope")


def get_effective_profile(company, fiscal_year, on_date):
	"""Read a visible submitted snapshot for review. Never grants spending authority."""
	if not company or not fiscal_year or not on_date:
		frappe.throw(_("Specify the company, fiscal year and review date."))
	date = getdate(on_date)
	names = frappe.get_list(
		"EQAC Finance Profile",
		filters={
			"company": company,
			"fiscal_year": fiscal_year,
			"docstatus": 1,
			"effective_from": ("<=", date),
			"effective_to": (">=", date),
		},
		pluck="name",
		limit_page_length=2,
	)
	if not names:
		return None
	if len(names) > 1:
		frappe.throw(_("Multiple submitted profiles cover this date. Review the configuration."))
	doc = frappe.get_doc("EQAC Finance Profile", names[0])
	doc.check_permission("read")
	return doc


def review_account(company, fiscal_year, on_date, code, department=None):
	"""Resolve an exact department override or leaf default for authorized review."""
	profile = get_effective_profile(company, fiscal_year, on_date)
	if not profile:
		return None
	code = (code or "").strip()
	account = next((r.account for r in profile.classifications if r.code == code and not r.is_group), None)
	if not account:
		frappe.throw(_("Select a leaf classification in the effective profile."))
	if department is not None:
		_check_visible_leaf("Department", company, department)
		for row in profile.department_mappings:
			if row.code == code and row.department == department:
				account = row.account
				break
	_check_visible_leaf("Account", company, account)
	return account


def _check_visible_leaf(doctype, company, name):
	if (
		not isinstance(name, str)
		or not name
		or frappe.get_list(
			doctype,
			filters={"name": name, "company": company, "disabled": 0, "is_group": 0},
			pluck="name",
			limit_page_length=1,
		)
		!= [name]
	):
		frappe.throw(_("The selected department or account is unavailable for this company."))
