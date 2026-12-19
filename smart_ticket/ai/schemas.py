def validate_classification(data, allowed):
    """Retourne un dict propre ou None si la sortie du LLM est inutilisable."""
    if not isinstance(data, dict):
        return None
    category = data.get("category")
    if category not in allowed:
        return None
    return {
        "category": category,
        "explanation": str(data.get("explanation", ""))[:500],
        "solution_suggestion": str(data.get("solution_suggestion", ""))[:2000],
    }
