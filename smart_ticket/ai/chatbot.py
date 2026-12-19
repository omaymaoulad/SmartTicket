import re
import uuid
import frappe
 
from smart_ticket.ai.ollama_client import chat_text, OllamaError
from smart_ticket.ai.permissions import build_where
from smart_ticket.ai.prompts import CHATBOT_SYSTEM
from smart_ticket.ai.retriever import retrieve
 
MY_TICKETS = re.compile(r"(mes tickets|mon ticket|my tickets|tickets ouverts|où en est)", re.I)
NO_ANSWER = ("Je ne dispose pas d'une information vérifiée pour répondre à cette question. "
             "Voulez-vous créer un ticket pour que le support vous aide ?")
 
 
def _history_key(user, conversation_id):
    return "st_chat:%s:%s" % (user, conversation_id)
 
 
def _load_history(user, cid):
    return frappe.cache().get_value(_history_key(user, cid)) or []
 
 
def _save_history(user, cid, history, size):
    # Mémoire courte (expire en 1 h) : pas d'historique infini
    frappe.cache().set_value(_history_key(user, cid), history[-size:], expires_in_sec=3600)
 
 
def _my_tickets(user):
    # get_list applique les permissions ERPNext : jamais les tickets d'un autre
    rows = frappe.get_list("Issue", filters={"raised_by": user},
                           fields=["name", "subject", "status"], order_by="creation desc",
                           limit_page_length=5)
    if not rows:
        return "Vous n'avez aucun ticket enregistré."
    return "Vos derniers tickets :\n" + "\n".join(
        "- %s : %s (%s)" % (r.name, r.subject, r.status) for r in rows)
 
 
def answer_question(user, message, conversation_id=None):
    s = frappe.get_cached_doc("Ticket Settings")
    if not s.chatbot_enabled or not s.llm_enabled:
        return {"answer": "L'assistant est désactivé. Vous pouvez créer un ticket.",
                "sources": [], "suggest_ticket": True, "conversation_id": conversation_id}
 
    cid = conversation_id or uuid.uuid4().hex[:12]
    if MY_TICKETS.search(message):
        return {"answer": _my_tickets(user), "sources": [], "suggest_ticket": False,
                "conversation_id": cid}
 
    hits = retrieve(message, top_k=s.rag_top_k or 4,
                    where=build_where(user, ["help_article", "faq_file"]),
                    min_similarity=s.min_similarity or 0.45)
    if not hits:
        return {"answer": NO_ANSWER, "sources": [], "suggest_ticket": True,
                "conversation_id": cid}
 
    context = "\n\n".join("[%s]\n%s" % (h["metadata"].get("title"), h["text"]) for h in hits)[:6000]
    history = _load_history(user, cid)
    messages = [{"role": "system", "content": CHATBOT_SYSTEM}] + history + [{
        "role": "user",
        "content": "<<<EXTRAITS>>>\n%s\n<<<FIN>>>\n\nQuestion : %s" % (context, message)}]
    try:
        answer = chat_text(messages)
    except OllamaError:
        return {"answer": "Le service IA est momentanément indisponible. "
                          "Voulez-vous créer un ticket ?",
                "sources": [], "suggest_ticket": True, "conversation_id": cid}
 
    _save_history(user, cid, history + [{"role": "user", "content": message},
                                         {"role": "assistant", "content": answer}],
                  s.chat_history_size or 6)
    seen, sources = set(), []
    for h in hits:
        key = (h["metadata"]["source_type"], h["metadata"]["source_id"])
        if key not in seen:
            seen.add(key)
            sources.append({"title": h["metadata"].get("title"), "id": h["metadata"]["source_id"],
                            "type": h["metadata"]["source_type"]})
    return {"answer": answer, "sources": sources, "suggest_ticket": False,
            "conversation_id": cid}
