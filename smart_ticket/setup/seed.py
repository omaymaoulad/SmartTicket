import frappe
from frappe.utils.password import update_password
 
CATEGORIES = ["Procédures IT", "VPN & Réseau", "Imprimantes", "Comptes & Accès"]
 
ARTICLES = [
    ("Comment réinitialiser mon mot de passe ?", "Comptes & Accès",
     "<ol><li>Ouvrez la page de connexion et cliquez sur « Mot de passe oublié ? ».</li>"
     "<li>Saisissez votre adresse e-mail professionnelle.</li>"
     "<li>Ouvrez le lien de réinitialisation reçu (valable 24 heures).</li>"
     "<li>Choisissez un nouveau mot de passe d'au moins 12 caractères.</li></ol>"
     "<p>Compte verrouillé : attendez 15 minutes puis réessayez, sinon créez un ticket "
     "« Compte et accès ».</p>"),
    ("Compte verrouillé : que faire ?", "Comptes & Accès",
     "<p>Après plusieurs tentatives échouées, le compte est verrouillé 15 minutes. "
     "Attendez puis réessayez. Si le blocage persiste, créez un ticket en indiquant l'heure "
     "de la dernière tentative.</p>"),
    ("Configuration du VPN", "VPN & Réseau",
     "<ol><li>Installez le client VPN depuis le portail logiciel.</li>"
     "<li>Saisissez l'adresse du serveur fournie par le support.</li>"
     "<li>Connectez-vous avec vos identifiants professionnels.</li></ol>"),
    ("Erreur 691 du VPN", "VPN & Réseau",
     "<p>L'erreur 691 signifie que les identifiants sont refusés. Vérifiez votre mot de passe, "
     "l'état de votre compte puis réinstallez le client VPN si nécessaire.</p>"),
    ("Wi-Fi connecté sans accès Internet", "VPN & Réseau",
     "<ol><li>Désactivez puis réactivez le Wi-Fi.</li><li>Redémarrez le poste.</li>"
     "<li>Testez avec un câble réseau.</li></ol>"),
    ("Résoudre un problème d'impression", "Imprimantes",
     "<ol><li>Vérifiez que l'imprimante est allumée et connectée au réseau.</li>"
     "<li>Annulez les documents bloqués dans la file.</li>"
     "<li>Redémarrez le spouleur d'impression.</li>"
     "<li>Supprimez puis ajoutez de nouveau l'imprimante.</li></ol>"),
    ("Demander l'installation d'un logiciel", "Procédures IT",
     "<p>Consultez la liste des logiciels autorisés sur le portail. Si le logiciel y figure, "
     "installez-le depuis le portail, sinon créez un ticket « Logiciel » avec la justification.</p>"),
    ("Comment créer un ticket ?", "Procédures IT",
     "<ol><li>Ouvrez Smart Ticket puis cliquez sur « Nouveau Ticket ».</li>"
     "<li>Renseignez le sujet, la catégorie, l'impact et l'urgence.</li>"
     "<li>Décrivez le problème et joignez une capture d'écran si possible.</li>"
     "<li>Cliquez sur « Créer le Ticket ».</li></ol>"),
]
 
RULES = [
    ("imprimante,imprimer,impression,toner,bourrage,pilote", "Imprimante", "IT"),
    ("vpn,wifi,wi-fi,réseau,internet,dns,connexion", "Réseau", "Réseau"),
    ("outlook,mail,e-mail,messagerie,boîte,courriel", "Messagerie", "IT"),
    ("mot de passe,compte,bloqué,verrouillé,accès,identifiant", "Compte et accès", "IT"),
    ("installation,installer,logiciel,licence,mise à jour,application", "Logiciel", "Applications"),
    ("écran,clavier,souris,ordinateur,pc,démarre,batterie,hardware", "Hardware", "IT"),
]
 
USERS = [
    ("demandeur@example.com", "Salma Jaghoua", "Ticket Requester"),
    ("agent@example.com", "Mohamed Khalil", "Ticket Agent"),
    ("manager@example.com", "Sami Alaoui", "Ticket Manager"),
]
 
 
def create_help_content():
    for name in CATEGORIES:
        if not frappe.db.exists("Help Category", name):
            frappe.get_doc({"doctype": "Help Category", "category_name": name,
                            "published": 1}).insert(ignore_permissions=True)
    for title, category, content in ARTICLES:
        if not frappe.db.exists("Help Article", {"title": title}):
            frappe.get_doc({"doctype": "Help Article", "title": title, "category": category,
                            "content": content, "published": 1}).insert(ignore_permissions=True)
 
 
def create_rules():
    for keywords, issue_type, department in RULES:
        if not frappe.db.exists("Ticket Rule", {"issue_type": issue_type}):
            frappe.get_doc({"doctype": "Ticket Rule", "enabled": 1, "keywords": keywords,
                            "issue_type": issue_type, "department": department}
                           ).insert(ignore_permissions=True)
 
 
def create_users():
    for email, full_name, role in USERS:
        if frappe.db.exists("User", email):
            user = frappe.get_doc("User", email)
        else:
            user = frappe.get_doc({"doctype": "User", "email": email, "first_name": full_name,
                                   "send_welcome_email": 0, "enabled": 1,
                                   "new_password": "Test@12345"})
            user.insert(ignore_permissions=True)
        update_password(email, "Test@12345")
        if not frappe.db.exists("Has Role", {"parent": email, "role": role}):
            user.append("roles", {"role": role})
            user.save(ignore_permissions=True)
    if not frappe.db.exists("Support Agent", {"user": "agent@example.com"}):
        frappe.get_doc({"doctype": "Support Agent", "user": "agent@example.com",
                        "full_name": "Mohamed Khalil", "department": "IT",
                        "is_available": 1, "max_open_tickets": 8}
                       ).insert(ignore_permissions=True)
 
 
def run():
    from smart_ticket.setup.install import create_issue_types
    create_issue_types()
    create_help_content()
    create_rules()
    create_users()
    frappe.db.commit()
