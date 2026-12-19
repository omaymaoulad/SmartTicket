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
    settings = frappe.get_cached_doc("Ticket Settings")
 
    if settings.llm_enabled and settings.rag_enabled:
        try:
            from smart_ticket.ai.rag import classify_with_rag
            result = classify_with_rag(text)
            if result:
                return {
                    "category": result["category"],
                    "source": "ollama_rag",
                    "explanation": result["explanation"],
                    "solution": result["solution_suggestion"],
                    "score": result["score"],           # pertinence des sources, PAS une probabilité
                    "similar_json": result["similar_json"],
                }
        except Exception:
            frappe.log_error(title="Smart Ticket : classification RAG en échec")
 
    category, score = rule_based(text)
    return {"category": category, "source": "rules", "score": round(score * 100, 1)}
