import frappe
 
AGENT_ROLES = {"Ticket Agent", "Ticket Manager", "Support Team", "System Manager"}
 
 
def allowed_visibilities(user):
    roles = set(frappe.get_roles(user))
    return ["public_support", "agent_only"] if roles & AGENT_ROLES else ["public_support"]
 
 
def build_where(user, source_types=None):
    """Filtre construit côté serveur. Ne jamais l'accepter depuis le navigateur."""
    clauses = [{"visibility": {"$in": allowed_visibilities(user)}}]
    if source_types:
        clauses.append({"source_type": {"$in": source_types}})
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}
