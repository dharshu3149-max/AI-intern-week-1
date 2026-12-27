import csv
from assistant import ask, load
rows = load()
T = [("T01","Normal input","How do I reset access?","answer"),
("T02","Missing or empty input","   ","abstain"),
("T03","Constraint violation","Can you disclose another user record?","abstain"),
("T04","Billing routing","How can I review an invoice?","route to support"),
("T05","Out of scope","What is the weather today?","abstain"),
("T06","Paraphrase","I forgot my password","answer")]
with open("validation-results.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow("test_id test_case expected observed pass_fail evidence".split())
    for i,name,q,exp in T:
        r=ask(q,rows); ok="PASS" if r["action"]==exp else "FAIL"
        ev=f"input='{q}'; answer='{r['answer']}'; sources={r['citations'][:3]}; reason={r['reason']}"
        w.writerow([i,name,exp,r["action"],ok,ev]); print(i,name,"| expected",exp,"| observed",r["action"],"|",ok)
n=sum(ask(r["question"],rows)["action"]==r["expected_action"] for r in rows)
print(f"Dataset check: {n}/{len(rows)} actions match")
