"""Exact-match support intent checker. Usage: python run_tests.py [data.csv]"""
import csv, sys
from collections import defaultdict

PATH = sys.argv[1] if len(sys.argv) > 1 else "practice-data.csv"
FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]
ACTIONS = {"answer", "route to support", "abstain"}
FALLBACK = "No verified answer is available."

def norm(s):
    return " ".join((s or "").lower().split())

def validate(r):
    errors = ["missing " + f for f in FIELDS if not (r.get(f) or "").strip()]
    a = (r.get("expected_action") or "").strip()
    if a and a not in ACTIONS:
        errors.append("invalid expected_action: " + a)
    return errors

def respond(question, kb):
    if not norm(question):
        return "rejected: empty question"
    return kb.get(norm(question), ("abstain", FALLBACK))[0]

def write(name, header, rows):
    with open(name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

with open(PATH, newline="", encoding="utf-8-sig") as f:
    data = list(csv.DictReader(f))

bad = {r.get("case_id"): validate(r) for r in data if validate(r)}
kb, groups = {}, defaultdict(list)
for r in data:
    if r.get("case_id") in bad:
        continue
    kb[norm(r["question"])] = (r["expected_action"], r["reference_answer"])
    groups[(r["intent"], r["question"], r["reference_answer"], r["expected_action"])].append(r["case_id"])

write("intent_matrix.csv",
      ["intent", "question", "expected_answer", "expected_action", "abstains", "record_count", "case_ids"],
      [[i, q, a, act, "yes" if act == "abstain" else "no", len(ids), "; ".join(ids)]
       for (i, q, a, act), ids in groups.items()])

tests = []
def record(tid, case, expected, observed, evidence):
    tests.append([tid, case, expected, observed, "PASS" if expected == observed else "FAIL", evidence])

q = "How do I reset access?"
record("T01", "Normal input", "answer", respond(q, kb), "Question: " + q)
record("T02", "Missing or empty input", "rejected: empty question", respond("", kb), "Synthetic: empty string")
synthetic = dict(zip(FIELDS, ["SYN-001", "billing question", "Can you refund me now?", "Refund issued.", "refund"]))
record("T03", "Constraint violation", "invalid expected_action: refund", "; ".join(validate(synthetic)) or "accepted",
       "Synthetic record SYN-001 with a disallowed action")
q = "What is the weather today?"
record("T04", "Unknown question", "abstain", respond(q, kb), "Synthetic question: " + q)
matched = sum(respond(r["question"], kb) == r["expected_action"] for r in data)
record("T05", "All practice records", f"{len(data)}/{len(data)} match", f"{matched}/{len(data)} match",
       f"Replayed every row of {PATH} (same data used to build the lookup)")

write("validation_results.csv", ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"], tests)
log = [f"Input: {PATH} | records: {len(data)} | invalid: {len(bad)} | unique intents: {len(groups)}"]
log += [" | ".join(t) for t in tests]
open("test_log.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
