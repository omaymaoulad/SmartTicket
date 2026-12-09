import re
import frappe
 
def _normalize(text):
    return re.sub(r"\s+", " ", (text or "").lower())
 
def rule_based(text):
    """Retourne (catégorie, score 0-1). Utilise les Ticket Rule actives."""
    text = _normalize(text)
    best, best_score = "Autre", 0.0
    rules = frappe.get_all("Ticket Rule", filters={"enabled": 1},
                           fields=["issue_type", "keywords"])
    for rule in rules:
        words = [w.strip().lower() for w in (rule.keywords or "").split(",") if w.strip()]
        if not words:
            continue
        hits = sum(1 for w in words if w in text)
        score = hits / len(words)
        if hits and score >= best_score:
            best, best_score = rule.issue_type, min(1.0, score + 0.2 * hits)
    return best, best_score
  
def classify(text):
    # Version initiale (phase 3) : règles seulement. La branche IA est ajoutée en phase 9.
    category, score = rule_based(text)
    return {"category": category, "confidence": round(score * 100, 1), "source": "rules"}
