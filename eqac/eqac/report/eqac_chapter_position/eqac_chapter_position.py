"""Sum readable budget lines by version and root without merging unrelated codes."""

import frappe
from frappe import _

from eqac.eqac.report.eqac_budget_position.eqac_budget_position import positions


def execute(filters=None):
	columns, lines = positions(filters, with_profile=True)
	amounts = [c for c in columns if c["fieldtype"] == "Currency"]
	columns = [
		dict(
			label=_("EQAC Finance Profile"),
			fieldname="profile",
			fieldtype="Link",
			options="EQAC Finance Profile",
			width=175,
		),
		dict(label=_("Classification Code"), fieldname="code", fieldtype="Data", width=120),
		dict(label=_("EQAC Budget Chapter"), fieldname="chapter", fieldtype="Data", width=340),
		*[c for c in columns if c["fieldname"] == "currency"],
		*amounts,
	]
	trees = {}
	totals = {}
	for line in lines:
		version = line["profile"]
		if version not in trees:
			profile = frappe.get_doc("EQAC Finance Profile", version)
			profile.check_permission("read")
			trees[version] = {r.code: r for r in profile.classifications}
		tree = trees[version]
		code = line["code"]
		visited = set()
		while code in tree and tree[code].parent_code and code not in visited:
			visited.add(code)
			code = tree[code].parent_code
		if code in visited or code not in tree:
			frappe.throw(_("Inconsistent budget history. Review the allocation."))
		key = (version, code, line["currency"])
		if key not in totals:
			totals[key] = dict(
				profile=version,
				code=code,
				chapter=tree[code].arabic_name if tree[code].is_group else _("No chapter assigned"),
				currency=line["currency"],
			)
		for column in amounts:
			field = column["fieldname"]
			totals[key][field] = totals[key].get(field, 0) + line[field]
	return columns, [totals[key] for key in sorted(totals)]
