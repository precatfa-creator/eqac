app_name = "eqac"
app_title = "EQAC"
app_publisher = "ARD"
app_description = "EQAC"
app_email = "support@ard.ly"
app_license = "mit"

# Apps
# ------------------

QAA_ICON = "/assets/eqac/images/qaa/qaa-icon.png"
app_logo_url = QAA_ICON
website_context = {"favicon": QAA_ICON, "splash_image": QAA_ICON}

required_apps = ["erpnext"]

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "eqac",
		"logo": QAA_ICON,
		"title": "Public Financial Management",
		"route": "/desk/eqac/public-financial-management",
		"sequence_id": 3,
	}
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/eqac/css/desk.css"
# app_include_js = "/assets/eqac/js/eqac.js"

# include js, css files in header of web template
# web_include_css = "/assets/eqac/css/eqac.css"
# web_include_js = "/assets/eqac/js/eqac.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "eqac/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "eqac/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "eqac.utils.jinja_methods",
# 	"filters": "eqac.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "eqac.install.before_install"
after_install = "eqac.install.set_branding"
after_migrate = ["eqac.install.set_branding"]

# Uninstallation
# ------------

# before_uninstall = "eqac.uninstall.before_uninstall"
# after_uninstall = "eqac.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "eqac.utils.before_app_install"
# after_app_install = "eqac.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "eqac.utils.before_app_uninstall"
# after_app_uninstall = "eqac.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "eqac.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "eqac.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["eqac.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"eqac.tasks.all"
# 	],
# 	"daily": [
# 		"eqac.tasks.daily"
# 	],
# 	"hourly": [
# 		"eqac.tasks.hourly"
# 	],
# 	"weekly": [
# 		"eqac.tasks.weekly"
# 	],
# 	"monthly": [
# 		"eqac.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "eqac.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "eqac.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "eqac.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "eqac.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["eqac.utils.before_request"]
# after_request = ["eqac.utils.after_request"]

# Job Events
# ----------
# before_job = ["eqac.utils.before_job"]
# after_job = ["eqac.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"eqac.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


doc_events = {
	"Purchase Order": {
		"before_submit": "eqac.public_finance.procurement.check_order",
		"before_update_after_submit": "eqac.public_finance.procurement.check_order",
	},
	"Purchase Invoice": {
		"before_update_after_submit": "eqac.public_finance.accounting.protect_allocations",
		"on_submit": "eqac.public_finance.accounting.recognize_invoice",
		"on_cancel": "eqac.public_finance.accounting.reverse_voucher",
	},
	"Payment Entry": {
		"before_update_after_submit": "eqac.public_finance.accounting.protect_allocations",
		"on_submit": "eqac.public_finance.accounting.post_payment",
		"on_cancel": "eqac.public_finance.accounting.reverse_voucher",
	},
}
