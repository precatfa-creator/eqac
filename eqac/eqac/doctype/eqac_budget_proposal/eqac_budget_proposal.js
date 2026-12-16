(() => {
	{% include "eqac/public/js/planning_scope.js" %}
	frappe.ui.form.on("EQAC Budget Proposal", planning_scope());
})();
