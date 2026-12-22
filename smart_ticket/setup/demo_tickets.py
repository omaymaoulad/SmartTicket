import random

import frappe


MODELS = [
    ("Imprimante ne fonctionne pas", "L'imprimante du bureau 3 n'imprime plus.", "Individuel", "Moyenne"),
    ("Accès VPN bloqué", "Erreur 691 à la connexion VPN depuis ce matin.", "Individuel", "Élevée"),
    ("Problème avec Outlook", "Outlook ne reçoit plus de messages.", "Département", "Moyenne"),
    ("Compte bloque", "Trop de tentatives de connexion, compte verrouille.", "Individuel", "Moyenne"),
    ("Demande d'installation", "Besoin de Visual Studio Code sur mon poste.", "Individuel", "Faible"),
    ("Wi-Fi sans Internet", "Connecté au Wi-Fi mais aucun site ne s'ouvre.", "Département", "Moyenne"),
    ("PC ne démarre plus", "Mon ordinateur ne démarre plus depuis ce matin.", "Individuel", "Élevée"),
    ("Serveur de fichiers inaccessible", "Plus personne ne peut ouvrir les dossiers partagés.", "Organisation", "Élevée"),
]

STATUSES = ["Open", "Open", "Replied", "Resolved", "Resolved", "Closed"]


def run(count=40):
    random.seed(2026)
    created = 0
    for i in range(count):
        subject, description, impact, urgency = random.choice(MODELS)
        demo_subject = "%s - Démo %02d" % (subject, i + 1)
        if frappe.db.exists("Issue", {"subject": demo_subject, "raised_by": "demandeur@example.com",
                                      "description": description}):
            continue

        doc = frappe.get_doc({
            "doctype": "Issue",
            "subject": demo_subject,
            "description": description,
            "raised_by": "demandeur@example.com",
            "st_impact": impact,
            "st_urgency": urgency,
        }).insert(ignore_permissions=True)

        status = random.choice(STATUSES)
        values = {"status": status}
        if status in ("Resolved", "Closed"):
            values["resolution_details"] = "Probleme resolu : " + description
        frappe.db.set_value("Issue", doc.name, values, update_modified=False)
        created += 1

    frappe.db.commit()
    return {"created": created}
