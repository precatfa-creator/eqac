from frappe import _


def get_data():
	return {
		"fieldname": "profile",
		"transactions": [
			{"label": _("Budget Planning"), "items": ["EQAC Budget Proposal", "EQAC Appropriation"]}
		],
	}
