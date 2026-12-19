import json

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
 
 
def _count(filters=None, or_filters=None):
    rows = frappe.get_list("Issue", filters=filters or [], or_filters=or_filters,
                            fields=[{"COUNT": "*", "as": "total"}])
    return rows[0]["total"] if rows else 0
 
 
@frappe.whitelist()
def get_dashboard_data(search=None, status=None, issue_type=None, agent=None,
                       mine=0, start=0, page_length=10):
    frappe.has_permission("Issue", "read", throw=True)
    user = frappe.session.user
 
    filters, or_filters = [], None
    if status:
        filters.append(["Issue", "status", "=", status])
    if issue_type:
        filters.append(["Issue", "issue_type", "=", issue_type])
    if int(mine or 0):
        agent = user
    if agent:
        filters.append(["Issue", "_assign", "like", "%" + agent + "%"])
    if search:
        like = "%" + search + "%"
        or_filters = [["Issue", "subject", "like", like], ["Issue", "name", "like", like]]
 
    closed = ["Resolved", "Closed"]
    kpis = {
        "total": _count(),
        "resolved": _count([["Issue", "status", "in", closed]]),
        "urgent": _count([["Issue", "priority", "in", ["Critique", "Haute"]],
                          ["Issue", "status", "not in", closed]]),
        "sla_failed": _count([["Issue", "agreement_status", "=", "Failed"]]),
    }
 
    rows = frappe.get_list(
        "Issue", filters=filters, or_filters=or_filters,
        fields=["name", "subject", "issue_type", "priority", "status", "creation", "_assign"],
        order_by="creation desc", start=int(start), page_length=int(page_length))
    for r in rows:
        users = json.loads(r.pop("_assign") or "[]")
        r["assigned_to"] = ", ".join(
            frappe.get_cached_value("User", u, "full_name") or u for u in users)
 
    return {"kpis": kpis, "rows": rows,
            "total_rows": _count(filters, or_filters),
            "start": int(start), "page_length": int(page_length)}
@frappe.whitelist()
def preview_priority(subject=None, description=None, impact=None, urgency=None):
    from smart_ticket.tickets.priority import compute_priority
    text = "%s %s" % (subject or "", description or "")
    priority, reason = compute_priority(text, impact, urgency)
    return {"priority": priority, "reason": reason}
 
 
@frappe.whitelist()
def reanalyze_ticket(issue):
    frappe.has_permission("Issue", "write", doc=issue, throw=True)
    frappe.db.set_value("Issue", issue, "st_ai_status", "Pending", update_modified=False)
    frappe.enqueue("smart_ticket.tickets.events.analyze_ticket_job",
                   queue="long", issue_name=issue)
    return True
@frappe.whitelist()
def test_ollama():
    frappe.only_for(["System Manager", "Ticket Manager"])
    from smart_ticket.ai.ollama_client import health_check, OllamaError
    try:
        return {"ok": True, "models": health_check()}
    except OllamaError:
        return {"ok": False, "models": []}
 
 
@frappe.whitelist()
def reindex_now():
    frappe.only_for(["System Manager", "Ticket Manager"])
    frappe.enqueue("smart_ticket.ai.indexer.reindex_knowledge", queue="long")
    return True
@frappe.whitelist()
def get_kb_overview(query=None):
    frappe.has_permission("Help Article", "read", throw=True)
    cats = frappe.get_all("Help Category", filters={"published": 1}, fields=["name"])
    for c in cats:
        c["count"] = frappe.db.count("Help Article", {"category": c.name, "published": 1})
    out = {"categories": cats}
    if query:
        like = "%" + query + "%"
        out["results"] = frappe.get_all("Help Article", filters={"published": 1},
            or_filters=[["title", "like", like], ["content", "like", like]],
            fields=["name", "title", "category"], limit=10)
    else:
        # Si le champ "helpful" n'existe pas sur votre version, triez par "modified desc"
        out["popular"] = frappe.get_all("Help Article", filters={"published": 1},
            fields=["name", "title"], order_by="helpful desc, modified desc", limit=5)
    return out
@frappe.whitelist()
@rate_limit(limit=20, seconds=60)
def ask_assistant(message, conversation_id=None):
    if not frappe.session.user or frappe.session.user == "Guest":
        frappe.throw(_("Veuillez vous connecter."), frappe.PermissionError)
    if not message or len(message) > 3000:
        frappe.throw(_("Message vide ou trop long."))
    from smart_ticket.ai.chatbot import answer_question
    return answer_question(user=frappe.session.user, message=message.strip(),
                           conversation_id=conversation_id)
