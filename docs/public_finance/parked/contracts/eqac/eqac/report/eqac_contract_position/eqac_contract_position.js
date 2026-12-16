frappe.query_reports["EQAC Contract Position"] = {
	filters: [
		{fieldname: "company", label: __("Government Entity"), fieldtype: "Link", options: "Company", reqd: 1},
		{fieldname: "as_of", label: __("As of Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1},
		{fieldname: "project", label: __("Development Project"), fieldtype: "Link", options: "Project",
			get_query: () => ({filters: {company: frappe.query_report.get_filter_value("company")}})},
		{fieldname: "supplier", label: __("Contractor"), fieldtype: "Link", options: "Supplier"},
	],
};
