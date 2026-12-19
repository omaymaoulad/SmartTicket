import csv
from pathlib import Path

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
