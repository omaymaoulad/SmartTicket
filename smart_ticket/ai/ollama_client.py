import requests
import frappe
 
class OllamaError(Exception):
    """Erreur contrôlée : jamais exposée telle quelle au navigateur."""
 
def _settings():
    return frappe.get_cached_doc("Ticket Settings")
 
def _url(path):
    base = (_settings().ollama_url or "http://host.docker.internal:11434").rstrip("/")
    return base + path
 
def _post(path, payload, timeout=None):
    timeout = timeout or (_settings().llm_timeout_seconds or 90)
    try:
        resp = requests.post(_url(path), json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as exc:
        frappe.log_error(title="Smart Ticket : appel Ollama en échec",
                         message="%s %s" % (path, type(exc).__name__))
        raise OllamaError("Service IA indisponible") from exc
 
 
def embed_texts(texts, model=None):
    model = model or (_settings().embed_model or "nomic-embed-text")
    try:
        data = _post("/api/embed", {"model": model, "input": texts})
        return data["embeddings"]
    except OllamaError:
        # Compatibility with older Ollama versions that expose /api/embeddings.
        for candidate in (model, "nomic-embed-text", "nomic-embed-text:latest"):
            candidate_embeddings = []
            try:
                for text in texts:
                    data = _post("/api/embeddings", {"model": candidate, "prompt": text})
                    candidate_embeddings.append(data["embedding"])
                return candidate_embeddings
            except OllamaError:
                continue
        raise OllamaError("Modèle d'embeddings Ollama indisponible")
 
 
def chat_json(messages, model=None):
    model = model or (_settings().llm_model or "qwen2.5:3b")
    data = _post("/api/chat", {
        "model": model, "messages": messages, "stream": False,
        "keep_alive": "10m", "options": {"temperature": 0},
    })
    return data["message"]["content"]
 
 
def chat_text(messages, model=None):
    model = model or (_settings().llm_model or "qwen2.5:3b")
    data = _post("/api/chat", {
        "model": model, "messages": messages, "stream": False,
        "keep_alive": "10m", "options": {"temperature": 0.2},
    })
    return data["message"]["content"]
 
 
def health_check():
    try:
        resp = requests.get(_url("/api/tags"), timeout=5)
        resp.raise_for_status()
        return [m["name"] for m in resp.json().get("models", [])]
    except requests.exceptions.RequestException as exc:
        raise OllamaError("Ollama inaccessible") from exc
