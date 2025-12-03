app_name = "agency_banking"
app_title = "Agency Banking"
app_publisher = "tafadzwa barwa"
app_description = "Agency Banking Transactions"
app_email = "t.barwa95@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "agency_banking",
# 		"logo": "/assets/agency_banking/logo.png",
# 		"title": "Agency Banking",
# 		"route": "/agency_banking",
# 		"has_permission": "agency_banking.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/agency_banking/css/agency_banking.css"
# app_include_js = "/assets/agency_banking/js/agency_banking.js"

# include js, css files in header of web template
# web_include_css = "/assets/agency_banking/css/agency_banking.css"
# web_include_js = "/assets/agency_banking/js/agency_banking.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "agency_banking/public/scss/website"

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
# app_include_icons = "agency_banking/public/icons.svg"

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
# 	"methods": "agency_banking.utils.jinja_methods",
# 	"filters": "agency_banking.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "agency_banking.install.before_install"
# after_install = "agency_banking.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "agency_banking.uninstall.before_uninstall"
# after_uninstall = "agency_banking.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "agency_banking.utils.before_app_install"
# after_app_install = "agency_banking.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "agency_banking.utils.before_app_uninstall"
# after_app_uninstall = "agency_banking.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "agency_banking.notifications.get_notification_config"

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
# 		"agency_banking.tasks.all"
# 	],
# 	"daily": [
# 		"agency_banking.tasks.daily"
# 	],
# 	"hourly": [
# 		"agency_banking.tasks.hourly"
# 	],
# 	"weekly": [
# 		"agency_banking.tasks.weekly"
# 	],
# 	"monthly": [
# 		"agency_banking.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "agency_banking.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "agency_banking.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "agency_banking.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["agency_banking.utils.before_request"]
# after_request = ["agency_banking.utils.after_request"]

# Job Events
# ----------
# before_job = ["agency_banking.utils.before_job"]
# after_job = ["agency_banking.utils.after_job"]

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
# 	"agency_banking.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

doc_events = {
    "AB Transaction": {
		"on_submit": "agency_banking.agency_banking.doctype.ab_transaction.ab_transaction.update_bank_balances",
		# "on_cancel": "agency_banking.agency_banking.doctype.ab_transaction.ab_transaction.reverse_transactions"
	},
}

fixtures = ["AB Service"]
