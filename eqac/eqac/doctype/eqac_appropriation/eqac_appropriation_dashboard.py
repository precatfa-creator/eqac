from frappe import _


def get_data():
	return {
		"fieldname": "appropriation",
		"transactions": [{"label": _("Budget Execution"), "items": ["EQAC Budget Event"]}],
	}
