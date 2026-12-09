import re
 
MATRIX = {
    ("Organisation", "Élevée"): "Critique",
    ("Organisation", "Moyenne"): "Haute",
    ("Organisation", "Faible"): "Moyenne",
    ("Département", "Élevée"): "Haute",
    ("Département", "Moyenne"): "Moyenne",
    ("Département", "Faible"): "Basse",
    ("Individuel", "Élevée"): "Moyenne",
    ("Individuel", "Moyenne"): "Basse",
    ("Individuel", "Faible"): "Basse",
}
ORDER = ["Basse", "Moyenne", "Haute", "Critique"]
 
CRITICAL_KEYWORDS = [
    "ransomware", "virus", "piratage", "données perdues", "serveur down", "panne générale",
    "plus personne", "tout le monde", "production arrêtée", "ne démarre plus",
]
 
 
def compute_priority(text, impact=None, urgency=None):
    impact = impact or "Individuel"
    urgency = urgency or "Moyenne"
    priority = MATRIX.get((impact, urgency), "Moyenne")
    reason = "Matrice impact (%s) x urgence (%s)" % (impact, urgency)
 
    lowered = (text or "").lower()
    hit = next((k for k in CRITICAL_KEYWORDS if k in lowered), None)
    # Un mot-clé critique relève la priorité au minimum à "Haute" (jamais "Critique" seul)
    if hit and ORDER.index(priority) < ORDER.index("Haute"):
        priority = "Haute"
        reason += " ; relevée à Haute (mot-clé critique : %s)" % hit
    return priority, reason
