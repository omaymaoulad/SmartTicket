import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter
from frappe.permissions import add_permission, update_permission_property
PRIORITIES = ["Critique", "Haute", "Moyenne", "Basse"]
ISSUE_TYPES = {
    "Hardware": "Ordinateur, écran, clavier, périphériques, panne matérielle.",
    "Logiciel": "Installation, mise à jour, erreur d'application, licence.",
    "Réseau": "Wi-Fi, réseau local, VPN, DNS, accès aux dossiers partagés.",
    "Compte et accès": "Mot de passe, compte verrouillé, droits d'accès.",
    "Imprimante": "Impression, bourrage, file d'attente, pilote.",
    "Messagerie": "Outlook, envoi/réception, boîte pleine, configuration.",
    "Autre": "Demande ne correspondant à aucune catégorie.",
}
ROLES = ["Ticket Agent", "Ticket Manager","Ticket Requester"]
DEPARTMENTS = "IT\nRéseau\nSystèmes\nApplications"
 
 
def after_install():
    setup_all()
 
 
def setup_all():
    create_roles()
    create_priorities()
    create_issue_types()
    create_issue_custom_fields()
    set_ticket_naming()
    set_issue_form()
    set_ai_field_permissions()
    set_issue_permissions()
    frappe.db.commit()


def set_issue_form():
    labels = {
        "subject": "Sujet",
        "issue_type": "Catégorie",
        "priority": "Priorité",
        "description": "Description",
        "raised_by": "Demandeur",
        "resolution_details": "Solution appliquée",
    }
    for fieldname, label in labels.items():
        make_property_setter("Issue", fieldname, "label", label, "Data")

    hidden_fields = (
        "customer",
        "company",
        "contact",
        "project",
        "product",
        "service_level_agreement",
        "service_level",
        "agreement_status",
        "first_response_time",
        "resolution_time",
    )
    for fieldname in hidden_fields:
        if frappe.get_meta("Issue").has_field(fieldname):
            make_property_setter("Issue", fieldname, "hidden", "1", "Check")

    make_property_setter("Issue", "priority", "read_only", "1", "Check")
    make_property_setter("Issue", "quick_entry", "default", "1", "Check")
 
 
def create_roles():
    for role in ROLES:
        if not frappe.db.exists("Role", role):
            frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(
                ignore_permissions=True)
 
 
def create_priorities():
    for name in PRIORITIES:
        if not frappe.db.exists("Issue Priority", name):
            frappe.get_doc({"doctype": "Issue Priority", "__newname": name}).insert(
                ignore_permissions=True)
 
 
def create_issue_types():
    for name, desc in ISSUE_TYPES.items():
        if not frappe.db.exists("Issue Type", name):
            frappe.get_doc({"doctype": "Issue Type", "__newname": name,
                            "description": desc}).insert(ignore_permissions=True)
 
 
def set_ticket_naming():
    # Numérotation ST-0001 comme dans les maquettes
    make_property_setter("Issue", "naming_series", "options", "ST-.####", "Text")
    make_property_setter("Issue", "naming_series", "default", "ST-.####", "Text")
 
 
def create_issue_custom_fields():
    fields = {
        "Issue": [
            dict(fieldname="st_section", label="Smart Ticket", fieldtype="Section Break",
                 insert_after="description"),
            dict(fieldname="st_impact", label="Impact", fieldtype="Select",
                 options="Individuel\nDépartement\nOrganisation", default="Individuel",
                 insert_after="st_section"),
            dict(fieldname="st_urgency", label="Urgence", fieldtype="Select",
                 options="Faible\nMoyenne\nÉlevée", default="Moyenne", insert_after="st_impact"),
            dict(fieldname="st_col1", fieldtype="Column Break", insert_after="st_urgency"),
            dict(fieldname="st_department", label="Département", fieldtype="Select",
                 options=DEPARTMENTS, insert_after="st_col1"),
            dict(fieldname="st_priority_reason", label="Justification de la priorité",
                 fieldtype="Small Text", read_only=1, insert_after="st_department"),
            dict(fieldname="st_category_locked", label="Catégorie corrigée par un agent",
                 fieldtype="Check", read_only=1, insert_after="st_priority_reason"),
            # --- Onglet Suggestions IA (lecture réservée aux agents : permlevel 1)
            dict(fieldname="st_ai_tab", label="Suggestions IA", fieldtype="Tab Break",
                 insert_after="st_category_locked", permlevel=1),
            dict(fieldname="st_ai_status", label="Statut de l'analyse IA", fieldtype="Select",
                 options="\nPending\nProcessing\nCompleted\nFallback\nError", read_only=1,
                 permlevel=1, insert_after="st_ai_tab"),
            dict(fieldname="st_ai_source", label="Source de la classification",
                 fieldtype="Data", read_only=1, permlevel=1, insert_after="st_ai_status"),
            dict(fieldname="st_predicted_category", label="Catégorie proposée",
                 fieldtype="Link", options="Issue Type", read_only=1, permlevel=1,
                 insert_after="st_ai_source"),
            dict(fieldname="st_retrieval_score", label="Pertinence des sources (%)",
                 fieldtype="Float", read_only=1, permlevel=1, insert_after="st_predicted_category"),
            dict(fieldname="st_ai_explanation", label="Explication", fieldtype="Small Text",
                 read_only=1, permlevel=1, insert_after="st_retrieval_score"),
            dict(fieldname="st_suggested_solution", label="Solution suggérée",
                 fieldtype="Long Text", read_only=1, permlevel=1,
                 insert_after="st_ai_explanation"),
            dict(fieldname="st_similar_json", label="Tickets similaires (JSON)", fieldtype="Code",
                 hidden=1, read_only=1, permlevel=1, insert_after="st_suggested_solution"),
            dict(fieldname="st_ai_panel", label="Panneau IA", fieldtype="HTML",
                 permlevel=1, insert_after="st_similar_json"),
            dict(fieldname="st_ai_feedback", label="Avis sur la suggestion", fieldtype="Select",
                 options="\nUtile\nPas utile", insert_after="st_ai_panel", permlevel=1),
        ]
    }
    create_custom_fields(fields, update=True)
 
 
def set_ai_field_permissions():
    # Les champs IA (permlevel 1) sont lisibles par les agents et managers uniquement
    for role in ["Support Team", "Ticket Agent", "Ticket Manager", "System Manager"]:
        if frappe.db.exists("Role", role):
            add_permission("Issue", role, 1)


def set_issue_permissions():
    # Demandeur : crée et ne voit/modifie QUE ses propres tickets
    add_permission("Issue", "Ticket Requester", 0)
    for ptype in ("create", "read", "write", "if_owner"):
        update_permission_property("Issue", "Ticket Requester", 0, ptype, 1)

    # Le demandeur doit pouvoir choisir une catégorie et lire les articles d'aide
    for dt in ("Issue Type", "Issue Priority", "Help Article", "Help Category"):
        add_permission(dt, "Ticket Requester", 0)

    # Agent et manager : accès complet au support
    for role in ("Ticket Agent", "Ticket Manager"):
        add_permission("Issue", role, 0)
        for ptype in ("create", "read", "write", "email", "export", "report", "print", "share"):
            update_permission_property("Issue", role, 0, ptype, 1)
    update_permission_property("Issue", "Ticket Manager", 0, "delete", 1)