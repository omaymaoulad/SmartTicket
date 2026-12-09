import frappe
from frappe.desk.form.assign_to import add as assign_add
 
 
def _open_load(user):
    return frappe.db.count("ToDo", {
        "reference_type": "Issue", "allocated_to": user, "status": "Open"})
 
 
def pick_agent(department):
    agents = frappe.get_all("Support Agent",
        filters={"department": department, "is_available": 1},
        fields=["user", "max_open_tickets"])
    candidates = []
    for a in agents:
        load = _open_load(a.user)
        if load < (a.max_open_tickets or 8):
            candidates.append((load, a.user))
    return min(candidates)[1] if candidates else None
 
 
def department_for(category):
    rule = frappe.db.get_value("Ticket Rule", {"issue_type": category, "enabled": 1},
                               "department")
    return rule or "IT"
 
 
def auto_assign(issue_name, category):
    if frappe.db.get_value("Issue", issue_name, "_assign") not in (None, "", "[]"):
        return None                        # déjà assigné (par un agent ou une règle)
    department = department_for(category)
    frappe.db.set_value("Issue", issue_name, "st_department", department,
                        update_modified=False)
    user = pick_agent(department)
    if user:
        assign_add({"doctype": "Issue", "name": issue_name, "assign_to": [user],
                    "description": "Affectation automatique (%s)" % department})
    return user
