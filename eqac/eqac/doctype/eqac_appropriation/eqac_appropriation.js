(() => {
	{% include "eqac/public/js/planning_scope.js" %}
	frappe.ui.form.on("EQAC Appropriation", planning_scope());
})();

frappe.ui.form.on("EQAC Appropriation Line", {
	code(frm, cdt, cdn) {
		const source = frm.eqac_requests?.get(locals[cdt][cdn].code);
		return frappe.model.set_value(cdt, cdn, {
			requested: source?.requested || 0,
			project: source?.project || null,
			funding_source: source?.funding_source || null,
		});
	},
});
