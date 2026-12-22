import chromadb
import frappe
 
COLLECTION = "smart_ticket_knowledge"
 
 
def _client():
    # Dossier PRIVÉ du site : jamais servi par le navigateur, inclus dans les sauvegardes
    path = frappe.get_site_path("private", "smart_ticket_chroma")
    return chromadb.PersistentClient(path=path)
 
 
def get_collection():
    return _client().get_or_create_collection(
        name=COLLECTION, metadata={"hnsw:space": "cosine"})
 
 
def reset_collection():
    client = _client()
    try:
        client.delete_collection(COLLECTION)
    except Exception:
        pass
    return client.get_or_create_collection(
        name=COLLECTION, metadata={"hnsw:space": "cosine"})
 
 
def delete_source(collection, source_type, source_id):
    collection.delete(where={"$and": [
        {"source_type": source_type}, {"source_id": source_id}]})


def collection_count():
    """Return the number of indexed passages as a CLI/API-friendly integer."""
    return get_collection().count()
