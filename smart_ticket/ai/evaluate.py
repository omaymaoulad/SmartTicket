import csv
from pathlib import Path
import statistics
import time
from smart_ticket.ai.permissions import build_where
from smart_ticket.ai.retriever import retrieve
 
 
def recall_at_k(k=4, path=None):
    path = path or Path(__file__).parent / "knowledge" / "eval_questions.csv"
    ok = total = 0
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            hits = retrieve(row["question"], top_k=k, where=build_where("Administrator"))
            titles = [h["metadata"].get("title") for h in hits]
            ok += row["expected_title"] in titles
            total += 1
    return {"k": k, "questions": total, "recall": round(ok / total, 3) if total else None}

 
 
def classification_accuracy(path=None):
    from smart_ticket.ai.rag import classify_with_rag
    from smart_ticket.tickets.classifier import rule_based
    path = path or Path(__file__).parent / "knowledge" / "eval_tickets.csv"
    rules_ok = rag_ok = total = 0
    errors = {}
    with open(path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            expected = row["expected_category"]
            total += 1
            category, _ = rule_based(row["text"])
            rules_ok += category == expected
            if category != expected:
                errors[expected] = errors.get(expected, 0) + 1
            try:
                result = classify_with_rag(row["text"])
                rag_ok += bool(result) and result["category"] == expected
            except Exception:
                pass
    return {"tickets": total, "rules": round(rules_ok / total, 3),
            "llm_rag": round(rag_ok / total, 3), "erreurs_regles_par_categorie": errors}
 
 
def latency(n=5):
    from smart_ticket.ai.embeddings import embed_one
    from smart_ticket.ai.ollama_client import chat_text
    question = "Comment réinitialiser mon mot de passe ?"
    times = {"embedding": [], "retrieval": [], "generation": []}
    for _ in range(n):
        t = time.perf_counter(); embed_one(question)
        times["embedding"].append(time.perf_counter() - t)
        t = time.perf_counter()
        retrieve(question, top_k=4, where=build_where("Administrator"))
        times["retrieval"].append(time.perf_counter() - t)
        t = time.perf_counter()
        chat_text([{"role": "user", "content": question}])
        times["generation"].append(time.perf_counter() - t)
    return {k: {"moyenne_s": round(statistics.mean(v), 2), "max_s": round(max(v), 2)}
            for k, v in times.items()}

