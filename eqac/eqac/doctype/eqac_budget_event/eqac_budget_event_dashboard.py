from frappe import _


def get_data():
	return {
		"fieldname": "source_event",
		"transactions": [{"label": _("Related Events"), "items": ["EQAC Budget Event"]}],
	}
