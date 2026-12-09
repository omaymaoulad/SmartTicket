import frappe
 
def before_insert(doc, method=None):
    from smart_ticket.tickets.priority import compute_priority
    text = "%s %s" % (doc.subject or "", doc.description or "")
    doc.priority, doc.st_priority_reason = compute_priority(
        text, doc.get("st_impact"), doc.get("st_urgency"))
    doc.st_ai_status = "Pending"
 
 
def validate(doc, method=None):
    if doc.is_new():
        return
    # Une modification humaine de la catégorie verrouille l'IA pour ce ticket
    if doc.has_value_changed("issue_type"):
        doc.st_category_locked = 1
    # Recalcul de la priorité si impact/urgence changent
    if doc.has_value_changed("st_impact") or doc.has_value_changed("st_urgency"):
        from smart_ticket.tickets.priority import compute_priority
        text = "%s %s" % (doc.subject or "", doc.description or "")
        doc.priority, doc.st_priority_reason = compute_priority(
            text, doc.get("st_impact"), doc.get("st_urgency"))
 
 
def after_insert(doc, method=None):
    frappe.enqueue(
        "smart_ticket.tickets.events.analyze_ticket_job",
        queue="long", issue_name=doc.name, enqueue_after_commit=True)
 
 
def analyze_ticket_job(issue_name):
    from smart_ticket.tickets.classifier import classify
    from smart_ticket.tickets.assignment import auto_assign
 
    def save(values):
        # db.set_value ne déclenche aucun hook : pas de boucle infinie
        frappe.db.set_value("Issue", issue_name, values, update_modified=False)
 
    doc = frappe.get_doc("Issue", issue_name)
    save({"st_ai_status": "Processing"})
    try:
        text = "%s %s" % (doc.subject or "", doc.description or "")
        result = classify(text)
        values = {
            "st_predicted_category": result["category"],
            "st_ai_source": result["source"],
            "st_ai_explanation": result.get("explanation", ""),
            "st_suggested_solution": result.get("solution", ""),
            "st_similar_json": result.get("similar_json", ""),
            "st_retrieval_score": result.get("score", 0),
            "st_ai_status": "Completed" if result["source"] == "ollama_rag" else "Fallback",
        }
        if not doc.get("st_category_locked"):
            values["issue_type"] = result["category"]
        save(values)
        auto_assign(issue_name, result["category"])
    except Exception:
        frappe.log_error(title="Smart Ticket : échec de l'analyse du ticket %s" % issue_name)
        save({"st_ai_status": "Error"})
    frappe.db.commit()
    frappe.publish_realtime("st_ai_done", {"issue": issue_name},
                            doctype="Issue", docname=issue_name)
