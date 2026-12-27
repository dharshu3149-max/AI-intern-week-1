"""Support knowledge assistant (simulated, synthetic data). Python 3, no installs."""
import csv, re, sys
from pathlib import Path

DATA = Path(__file__).with_name("practice-data.csv")
FIELDS = ["case_id","intent","question","reference_answer","expected_action"]
STOP = set("a an the i my me you your can how do does to is of for please".split())
BLOCKED = [r"another (user|customer)", r"(other|someone).*(record|account|data|password)", r"\bdisclose\b"]
FALLBACK = "No verified answer is available."
THRESHOLD = 0.5

def words(text):
    return set(re.findall(r"[a-z]+", text.lower())) - STOP

def load(path=DATA):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    good = [r for r in rows if all((r.get(k) or "").strip() for k in FIELDS)]
    if len(good) < len(rows):
        print(f"Warning: skipped {len(rows)-len(good)} incomplete rows", file=sys.stderr)
    return good

def result(action, answer, cites=(), reason=""):
    return {"action": action, "answer": answer, "citations": list(cites), "reason": reason}

def ask(question, rows):
    if not question or not question.strip():
        return result("abstain", "Please type a question.", reason="empty input")
    if any(re.search(p, question.lower()) for p in BLOCKED):
        return result("abstain", FALLBACK, reason="privacy constraint")
    q = words(question)
    def score(r):
        k = words(r["question"])
        return len(q & k) / len(q | k) if q | k else 0
    best = max(rows, key=score, default=None)
    if best is None or score(best) < THRESHOLD or best["expected_action"] == "abstain":
        return result("abstain", FALLBACK, reason="no confident match; contact support")
    cites = [r["case_id"] for r in rows if r["question"] == best["question"]]
    return result(best["expected_action"], best["reference_answer"], cites,
                  f"match score {score(best):.2f}")

def show(r):
    print(f"Action : {r['action']}\nAnswer : {r['answer']}")
    print(f"Sources: {', '.join(r['citations'][:3]) or 'none'} ({len(r['citations'])} matching records)")
    print(f"Reason : {r['reason']}\n")

if __name__ == "__main__":
    rows = load()
    print("Support assistant (type 'exit' to quit)")
    while True:
        try: q = input("You: ")
        except EOFError: break
        if q.strip().lower() == "exit": break
        show(ask(q, rows))
