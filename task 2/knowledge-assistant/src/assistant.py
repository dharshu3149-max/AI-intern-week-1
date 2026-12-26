"""Support knowledge assistant: TF-IDF retrieval with evidence-only answers."""
import csv, math, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]
STOP = set("a an the i my me you your can could how do does to is are of for on in it please what".split())
PRIVATE = re.compile(r"\b(another|other|someone|somebody)\b|\b(his|her|their)\b", re.I)
MIN_SCORE = 0.30      # minimum cosine similarity
MIN_COVERAGE = 0.50   # MORE than this share of question words must be in the record
NO_ANSWER = "No verified answer is available."

def tokens(text):
    return [w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP]

def build_kb(path=ROOT / "data/practice-data.csv"):
    """Merge duplicate rows into one knowledge entry that keeps every source case_id."""
    kb, rejected = {}, []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            missing = [k for k in FIELDS if not (row.get(k) or "").strip()]
            if missing:
                rejected.append((row.get("case_id"), missing))
                continue
            key = tuple(row[k] for k in FIELDS[1:])
            kb.setdefault(key, dict(zip(FIELDS[1:], key), case_ids=[]))["case_ids"].append(row["case_id"])
    return list(kb.values()), rejected

class Assistant:
    def __init__(self, kb):
        if not kb:
            raise ValueError("knowledge base is empty")
        self.kb = kb
        docs = [Counter(tokens(e["intent"] + " " + e["question"])) for e in kb]
        df = Counter(w for d in docs for w in d)
        self.idf = {w: math.log((1 + len(docs)) / (1 + n)) + 1 for w, n in df.items()}
        self.vectors = [self.vector(d) for d in docs]

    def vector(self, counts):
        v = {w: c * self.idf[w] for w, c in counts.items() if w in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}

    def ask(self, question):
        def abstain(reason, score=0.0):
            return {"action": "abstain", "answer": NO_ANSWER, "evidence": [], "score": round(score, 2), "reason": reason}
        words = tokens(question or "")
        if not words:
            return abstain("empty question")
        if PRIVATE.search(question):
            return abstain("asks about another person")
        q = self.vector(Counter(words))
        score, i = max((sum(x * v.get(w, 0) for w, x in q.items()), i) for i, v in enumerate(self.vectors))
        coverage = sum(w in self.vectors[i] for w in words) / len(words)
        if score < MIN_SCORE or coverage <= MIN_COVERAGE:
            return abstain("not enough evidence", score)
        entry = self.kb[i]
        if entry["expected_action"] == "abstain":
            return abstain("matched a record marked abstain", score)
        # The answer is copied from the record, never generated.
        return {"action": entry["expected_action"], "answer": entry["reference_answer"],
                "evidence": entry["case_ids"], "score": round(score, 2), "reason": "matched record"}

def show(r):
    ev = ", ".join(r["evidence"][:3]) + (f" (+{len(r['evidence']) - 3} more)" if len(r["evidence"]) > 3 else "")
    print(f"Action  : {r['action']}\nAnswer  : {r['answer']}\nEvidence: {ev or 'none'}\nScore   : {r['score']} ({r['reason']})\n")

if __name__ == "__main__":
    bot = Assistant(build_kb()[0])
    if len(sys.argv) > 1:
        show(bot.ask(" ".join(sys.argv[1:])))
    else:
        print("Ask a support question (type 'exit' to quit).")
        while True:
            try:
                q = input("> ")
            except (EOFError, KeyboardInterrupt):
                break
            if q.strip().lower() == "exit":
                break
            show(bot.ask(q))
