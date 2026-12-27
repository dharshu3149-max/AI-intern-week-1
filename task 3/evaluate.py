"""Swynex AI Task 3: evaluate grounded responses. Python standard library only."""
import csv, re
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]
FALLBACK = "No verified answer is available."
THRESHOLD = 0.5      # minimum word-overlap score needed to use a knowledge entry
MAX_CHARS = 300      # documented input constraint
STOP = set("a an the i my me you your do does how can what where is are to of for should".split())


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"{path}: no records")
    for n, row in enumerate(rows, 2):
        missing = [k for k in FIELDS if not (row.get(k) or "").strip()]
        if missing:  # never silently replace missing values
            raise ValueError(f"{path} line {n}: missing {missing}")
    return rows


def words(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP}


def build_kb(rows):
    kb = {}
    for r in rows:
        if r["expected_action"] != "abstain":   # unknowns are not knowledge
            kb.setdefault(r["question"], r)
    return list(kb.values())


def respond(question, kb):
    q = (question or "").strip()
    if not q:
        return {"action": "reject", "answer": "Question is empty.", "source": "", "score": 0.0}
    if len(q) > MAX_CHARS:
        return {"action": "reject", "answer": f"Question exceeds {MAX_CHARS} characters.", "source": "", "score": 0.0}
    best, score = None, 0.0
    for e in kb:
        a, b = words(q), words(e["question"])
        s = len(a & b) / len(a | b) if a | b else 0.0   # Jaccard similarity
        if s > score:
            best, score = e, s
    if score < THRESHOLD:
        return {"action": "abstain", "answer": FALLBACK, "source": "", "score": score}
    return {"action": best["expected_action"], "answer": best["reference_answer"],
            "source": best["case_id"], "score": score}


def write(name, rows):
    with open(ROOT / "outputs" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def evaluate(cases, kb, name):
    table = []
    for c in cases:
        r = respond(c["question"], kb)
        ok = r["action"] == c["expected_action"] and r["answer"] == c["reference_answer"]
        table.append({"case_id": c["case_id"], "intent": c["intent"], "question": c["question"],
                      "expected_action": c["expected_action"], "observed_action": r["action"],
                      "observed_answer": r["answer"], "source_case": r["source"],
                      "score": f"{r['score']:.2f}", "correct": int(ok)})
    write(name, table)
    return table


def validate(kb):
    tests = [("T01", "Normal input", "How do I reset access?", "answer"),
             ("T02", "Missing or empty input", "   ", "reject"),
             ("T03", "Constraint violation", "reset " * 100, "reject")]
    out = []
    for tid, label, question, expected in tests:
        r = respond(question, kb)
        out.append({"test_id": tid, "test_case": label, "expected": expected, "observed": r["action"],
                    "pass_fail": "PASS" if r["action"] == expected else "FAIL",
                    "evidence": f"input_length={len(question)}; reply={r['answer']}; source={r['source'] or 'none'}"})
    write("validation-results.csv", out)
    return out


def main():
    (ROOT / "outputs").mkdir(exist_ok=True)
    practice = load(ROOT / "data" / "practice-data.csv")
    heldout = load(ROOT / "data" / "heldout-questions-SYNTHETIC.csv")
    kb = build_kb(practice)
    for label, cases, name in [("In-sample (not held-out)", practice, "evaluation-practice.csv"),
                               ("Held-out synthetic", heldout, "evaluation-heldout.csv")]:
        t = evaluate(cases, kb, name)
        n = sum(x["correct"] for x in t)
        print(f"\n{label}: {n}/{len(t)} correct ({100*n/len(t):.1f}%)")
        for action in ["answer", "route to support", "abstain"]:
            g = [x for x in t if x["expected_action"] == action]
            print(f"  {action}: {sum(x['correct'] for x in g)}/{len(g)}")
        for x in t:
            if not x["correct"] and name.endswith("heldout.csv"):
                print(f"  FAIL {x['case_id']} {x['question']!r}: expected {x['expected_action']}, got {x['observed_action']}")
    print()
    for v in validate(kb):
        print(v["test_id"], v["test_case"], v["pass_fail"])


if __name__ == "__main__":
    main()
