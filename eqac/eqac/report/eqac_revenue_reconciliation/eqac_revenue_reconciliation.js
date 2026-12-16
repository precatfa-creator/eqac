frappe.query_reports["EQAC Revenue Reconciliation"] = {
	filters: [
		{fieldname: "include_bank", label: __("Show Direct Bank Matches"), fieldtype: "Check"},
		{fieldname: "company", label: __("Government Entity"), fieldtype: "Link", options: "Company", reqd: 1, default: frappe.defaults.get_user_default("Company")},
		{fieldname: "fiscal_year", label: __("Fiscal Year"), fieldtype: "Link", options: "Fiscal Year", reqd: 1, default: erpnext.utils.get_fiscal_year(frappe.datetime.get_today(), false, false)},
		{fieldname: "as_of", label: __("As of Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1},
		{fieldname: "revenue_code", label: __("Revenue Classification"), fieldtype: "Data"},
	],
};
