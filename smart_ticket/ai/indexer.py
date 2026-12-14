import csv
import re
from pathlib import Path
 
import frappe
from frappe.utils import now_datetime, strip_html_tags
 
from smart_ticket.ai.chunking import chunk_text
from smart_ticket.ai.embeddings import embed_many
from smart_ticket.ai.vector_store import get_collection, reset_collection, delete_source
 
KNOWLEDGE = Path(__file__).parent / "knowledge"
FILE_META = {  # fichier -> (catégorie, visibilité)
    "categories.md": ("Général", "public_support"),
    "priority_rules.md": ("Général", "agent_only"),
    "sla_policy.md": ("Général", "public_support"),
    "business_rules.md": ("Général", "agent_only"),
    "faq_password.md": ("Compte et accès", "public_support"),
    "faq_vpn.md": ("Réseau", "public_support"),
    "faq_network.md": ("Réseau", "public_support"),
    "faq_printer.md": ("Imprimante", "public_support"),
    "faq_email.md": ("Messagerie", "public_support"),
    "faq_software.md": ("Logiciel", "public_support"),
}
PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"),
    (re.compile(r"(?:\+?\d[\s.-]?){9,}"), "[tel]"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b"), "[ip]"),
    (re.compile(r"(?i)(password|mot de passe|token|api[_-]?key)\s*[:=]\s*\S+"), r"\1: [masqué]"),
]
 
 
def clean(text):
    text = strip_html_tags(text or "")
    for pattern, repl in PATTERNS:
        text = pattern.sub(repl, text)
    return re.sub(r"[ \t]+", " ", text).strip()
 
 
def _upsert(collection, source_type, source_id, title, category, visibility, text):
    text = clean(text)
    if not text:
        return 0
    delete_source(collection, source_type, source_id)
    chunks = chunk_text(text)
    vectors = embed_many(chunks)
    collection.upsert(
        ids=["%s:%s:%d" % (source_type, source_id, i) for i in range(len(chunks))],
        documents=chunks, embeddings=vectors,
        metadatas=[{"source_type": source_type, "source_id": str(source_id), "title": title,
                    "category": category or "", "visibility": visibility,
                    "updated_at": str(now_datetime().date())} for _ in chunks])
    return len(chunks)
 
 
def index_files(collection):
    for fname, (category, visibility) in FILE_META.items():
        f = KNOWLEDGE / fname
        if f.exists():
            _upsert(collection, "faq_file", fname, f.stem.replace("_", " ").title(),
                    category, visibility, f.read_text(encoding="utf-8"))
    seed = KNOWLEDGE / "seed_tickets.csv"
    if seed.exists():
        with seed.open(encoding="utf-8") as fh:
            for i, row in enumerate(csv.DictReader(fh)):
                text = "Problème : %s. %s\nSolution : %s" % (
                    row["subject"], row["description"], row["resolution"])
                _upsert(collection, "resolved_issue", "seed-%d" % i, row["subject"],
                        row["category"], "agent_only", text)
 
 
def index_help_articles(collection, name=None):
    filters = {"published": 1}
    if name:
        filters["name"] = name
    for a in frappe.get_all("Help Article", filters=filters,
                            fields=["name", "title", "category", "content"]):
        _upsert(collection, "help_article", a.name, a.title, a.category,
                "public_support", "%s\n\n%s" % (a.title, a.content))
 
 
def index_resolved_issues(collection):
    # Uniquement : tickets fermés/résolus AVEC solution renseignée (donc validée)
    for i in frappe.get_all("Issue", filters={"status": ["in", ["Resolved", "Closed"]],
                            "resolution_details": ["is", "set"]},
                            fields=["name", "subject", "description", "issue_type",
                                    "resolution_details"], limit=2000):
        text = "Problème : %s. %s\nSolution : %s" % (i.subject, i.description, i.resolution_details)
        _upsert(collection, "resolved_issue", i.name, i.subject, i.issue_type,
                "agent_only", text)
 
 
def reindex_knowledge():
    """Réindexation complète (tâche quotidienne ou bouton Manager)."""
    collection = reset_collection()
    index_files(collection)
    index_help_articles(collection)
    index_resolved_issues(collection)
    frappe.db.set_single_value("Ticket Settings", "last_reindex", now_datetime())
    frappe.db.commit()
 
 
def on_article_update(doc, method=None):
    frappe.enqueue("smart_ticket.ai.indexer.reindex_article", queue="long",
                   name=doc.name, enqueue_after_commit=True)
 
 
def reindex_article(name):
    collection = get_collection()
    if frappe.db.get_value("Help Article", name, "published"):
        index_help_articles(collection, name=name)
    else:
        delete_source(collection, "help_article", name)
