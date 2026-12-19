import json
import frappe
from smart_ticket.ai.ollama_client import chat_json
from smart_ticket.ai.permissions import build_where
from smart_ticket.ai.prompts import CLASSIFY_SYSTEM
from smart_ticket.ai.retriever import retrieve
from smart_ticket.ai.schemas import validate_classification
 
MAX_CONTEXT_CHARS = 5000
 
 
def classify_with_rag(ticket_text):
    s = frappe.get_cached_doc("Ticket Settings")
    allowed = frappe.get_all("Issue Type", pluck="name")
 
    # Contexte système : le résultat est lu par un agent, on autorise agent_only
    hits = retrieve(ticket_text, top_k=s.rag_top_k or 4,
                    where=build_where("Administrator", ["resolved_issue", "help_article"]),
                    min_similarity=s.min_similarity or 0.45)
    if not hits:
        return None                                  # aucune source pertinente -> fallback
 
    context = "\n\n".join("Source : %s\n%s" % (h["metadata"].get("title", "Historique"), h["text"])
                          for h in hits)[:MAX_CONTEXT_CHARS]
    messages = [
        {"role": "system", "content": CLASSIFY_SYSTEM},
        {"role": "user", "content":
            "Catégories autorisées : %s\n\n<<<CONTEXTE>>>\n%s\n<<<FIN CONTEXTE>>>\n\n"
            "Ticket : %s\n\nRéponds au format JSON." % (allowed, context, ticket_text)},
    ]
    try:
        data = validate_classification(json.loads(chat_json(messages)), allowed)
    except (ValueError, KeyError):
        return None                                  # JSON invalide -> fallback
    if not data:
        return None
 
    similar = [{"id": h["metadata"]["source_id"], "title": h["metadata"].get("title", "")}
               for h in hits if h["metadata"]["source_type"] == "resolved_issue"
               and not str(h["metadata"]["source_id"]).startswith("seed-")]
    data["score"] = round(max(h["similarity"] for h in hits) * 100, 1)
    data["similar_json"] = json.dumps(similar[:3])
    return data
