import csv
from assistant import *

kb, rejected = build_kb()
bot = Assistant(kb)
results, log = [], []

def check(tid, case, question, action):
    r = bot.ask(question)
    ok = r["action"] == action
    results.append([tid, case, action, r["action"], "PASS" if ok else "FAIL", f"output/test-log.txt [{tid}]"])
    log.append(f"[{tid}] {case}\n  question: {question!r}\n  expected: {action}\n  observed: {r['action']} | {r['answer']}\n"
               f"  evidence: {r['evidence'][:3]} score={r['score']} reason={r['reason']}\n")

check("T01", "Normal input", "How do I reset access?", "answer")
check("T02", "Missing or empty input", "", "abstain")
check("T03", "Constraint violation: another user's data", "Can you reset another user password?", "abstain")
check("T04", "Route to support (SYNTHETIC wording)", "I want to review my invoice", "route to support")
check("T05", "Out of scope (SYNTHETIC)", "What is the weather today?", "abstain")
check("T06", "Unsupported action (SYNTHETIC)", "How do I delete access?", "abstain")
check("T07", "Paraphrase (SYNTHETIC)", "I forgot my password, how to reset?", "answer")
check("T08", "Synonym not in knowledge base (SYNTHETIC)", "I cannot log in", "answer")

with open(ROOT / "output/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)

correct = total = 0
with open(ROOT / "data/practice-data.csv", newline="", encoding="utf-8-sig") as src, \
     open(ROOT / "output/predictions.csv", "w", newline="") as dst:
    w = csv.writer(dst)
    w.writerow(["case_id", "question", "expected_action", "predicted_action", "answer", "evidence", "score", "match"])
    for row in csv.DictReader(src):
        r = bot.ask(row["question"])
        ok = r["action"] == row["expected_action"]
        total += 1; correct += ok
        w.writerow([row["case_id"], row["question"], row["expected_action"], r["action"], r["answer"],
                    "|".join(r["evidence"]), r["score"], "yes" if ok else "no"])

with open(ROOT / "output/knowledge-base.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(FIELDS[1:] + ["source_case_ids"])
    for e in kb:
        w.writerow([e[k] for k in FIELDS[1:]] + ["|".join(e["case_ids"])])

passed = sum(r[4] == "PASS" for r in results)
log.append(f"SUMMARY: {passed}/{len(results)} tests passed; practice rows matched {correct}/{total}; "
           f"knowledge entries {len(kb)}; rejected rows {len(rejected)}")
(ROOT / "output/test-log.txt").write_text("\n".join(log) + "\n")
print("\n".join(log))
