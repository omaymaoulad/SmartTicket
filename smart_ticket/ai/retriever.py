import frappe

from smart_ticket.ai.embeddings import embed_one
from smart_ticket.ai.vector_store import get_collection


def retrieve(query, top_k=4, where=None, min_similarity=None):
    """
    Recherche les documents les plus pertinents dans la base RAG.

    Args:
        query: Question de l'utilisateur.
        top_k: Nombre maximal de résultats.
        where: Filtre de permissions ChromaDB.
        min_similarity: Seuil minimal de similarité.

    Returns:
        Liste des documents pertinents.
    """

    # 1. Récupérer le seuil depuis Ticket Settings
    if min_similarity is None:
        settings = frappe.get_cached_doc("Ticket Settings")
        min_similarity = settings.min_similarity or 0.45

    # 2. Récupérer la collection
    collection = get_collection()

    if collection.count() == 0:
        return []

    # 3. Transformer la question en embedding
    query_embedding = embed_one(query)

    # 4. Rechercher les documents similaires
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    # 5. Filtrer les résultats selon la similarité
    hits = []

    for doc, meta, dist in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0]
    ):
        similarity = 1 - dist

        if similarity >= min_similarity:
            hits.append({
                "text": doc,
                "metadata": meta,
                "similarity": similarity
            })

    # 6. Retourner uniquement les documents pertinents
    return hits
