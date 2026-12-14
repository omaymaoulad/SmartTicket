app_name = "smart_ticket"
app_title = "Smart_Ticket"
app_publisher = "salma & omayma"
app_description = "gestion des tickets"
app_email = "omaymaouladmoussa@gmail.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext"]

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
    {
 		"name": "smart_ticket",
		"logo": "/assets/smart_ticket/logo.jpeg",
 		"title": "Smart_Ticket",
 		"route": "/app/smart-ticket-dashboard",
 		#"has_permission": "smart_ticket.api.permission.has_app_permission",
 	}
 ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `smart_ticket/dock/smart_ticket/smart_ticket.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/smart_ticket/css/smart_ticket.css"
# app_include_js = "/assets/smart_ticket/js/smart_ticket.js"

# include js, css files in header of web template
web_include_css = "/assets/smart_ticket/css/smart_ticket.css"
# web_include_js = "/assets/smart_ticket/js/smart_ticket.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "smart_ticket/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"Issue": "public/js/issue.js", "Ticket Settings": "public/js/ticket_settings.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "smart_ticket/public/icons.svg"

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
# 	"methods": "smart_ticket.utils.jinja_methods",
# 	"filters": "smart_ticket.utils.jinja_filters"
# }

# Installation
# ------------

#before_install = "smart_ticket.install.before_install"
after_install = "smart_ticket.setup.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "smart_ticket.uninstall.before_uninstall"
# after_uninstall = "smart_ticket.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "smart_ticket.utils.before_app_install"
# after_app_install = "smart_ticket.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "smart_ticket.utils.before_app_uninstall"
# after_app_uninstall = "smart_ticket.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "smart_ticket.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "smart_ticket.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "smart_ticket.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["smart_ticket.search.awesomebar_results"]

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

doc_events = {
    "Issue": {
        "before_insert": "smart_ticket.tickets.events.before_insert",
        "validate": "smart_ticket.tickets.events.validate",
        "after_insert": "smart_ticket.tickets.events.after_insert",
    },
    "Help Article": {
        "on_update": "smart_ticket.ai.indexer.on_article_update",
    },

# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
}

# Scheduled Tasks
# ---------------

scheduler_events = {
# 	"all": [
# 		"smart_ticket.tasks.all"
# 	],
 	"daily": [
# 		"smart_ticket.tasks.daily",
        "smart_ticket.ai.indexer.reindex_knowledge",
 	],
# 	"hourly": [
# 		"smart_ticket.tasks.hourly"
# 	],
# 	"weekly": [
# 		"smart_ticket.tasks.weekly"
# 	],
# 	"monthly": [
# 		"smart_ticket.tasks.monthly"
# 	],
}

# Testing
# -------

# before_tests = "smart_ticket.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "smart_ticket.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "smart_ticket.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "smart_ticket.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["smart_ticket.utils.before_request"]
# after_request = ["smart_ticket.utils.after_request"]

# Job Events
# ----------
# before_job = ["smart_ticket.utils.before_job"]
# after_job = ["smart_ticket.utils.after_job"]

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
# 	"smart_ticket.auth.validate"
# ]

# on_social_login = "smart_ticket.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

