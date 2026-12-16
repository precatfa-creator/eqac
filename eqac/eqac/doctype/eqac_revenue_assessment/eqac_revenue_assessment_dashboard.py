from frappe import _


def get_data():
	return {
		"fieldname": "assessment",
		"transactions": [{"label": _("EQAC Revenue Management"), "items": ["EQAC Revenue Receipt"]}],
	}
