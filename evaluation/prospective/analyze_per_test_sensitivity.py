"""Summarize post hoc per-test gating without changing the archived primary score."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("--parent",required=True,type=Path)
p.add_argument("--replay",required=True,type=Path)
p.add_argument("--out",required=True,type=Path)
args=p.parse_args()
rows=[]
for path in sorted((args.parent/"executions").glob("*.json")):
    original=json.loads(path.read_text(encoding="utf-8"))
    r=json.loads((args.replay/path.name).read_text(encoding="utf-8"))
    assert original["source_sha256"]==r["source_sha256"] and original["listed_mutants"]==r["listed_mutants"]
    eligible=len(r["eligible_nodes"])
    assert len(r["mutants"])==r["listed_mutants"] if eligible else not r["mutants"]
    old=sum(m["assertion_failure"] for m in original["mutants"]) if original["reference"]["strict_pass"] and original["reference"]["assertion_observed"] else 0
    new=sum(bool(m["detecting_nodes"]) for m in r["mutants"])
    rows.append({"id":r["id"],"case_id":r["case_id"],"original_strict":original["reference"]["strict_pass"],"original_kills":old,
                 "eligible_nodes":eligible,"matched_node_kills":new,"listed_mutants":r["listed_mutants"],
                 "reference_status":r["reference"]["status"],"mutant_statuses":[m["evidence"]["status"] for m in r["mutants"]]})
assert len(rows)==384
total=sum(r["listed_mutants"] for r in rows)
strict=[r for r in rows if r["original_strict"]]
outside=[r for r in rows if not r["original_strict"]]
def summarize(rs):
    return {"suites":len(rs),"eligible_suites":sum(r["eligible_nodes"]>0 for r in rs),
            "eligible_nodes":sum(r["eligible_nodes"] for r in rs),"original_kills":sum(r["original_kills"] for r in rs),
            "matched_node_kills":sum(r["matched_node_kills"] for r in rs),"listed_pairs":sum(r["listed_mutants"] for r in rs)}
summary={"total":summarize(rows),"archived_gate_pass":summarize(strict),"archived_gate_fail":summarize(outside),
         "primary_score":sum(r["original_kills"] for r in rows)/total,
         "matched_node_score":sum(r["matched_node_kills"] for r in rows)/total,
         "reference_capture_status":dict(Counter(r["reference_status"] for r in rows)),
         "mutant_capture_status":dict(Counter(s for r in rows for s in r["mutant_statuses"])),
         "matched_positive":sum(r["matched_node_kills"]>0 for r in rows),
         "changed_kill_count":sum(r["original_kills"]!=r["matched_node_kills"] for r in rows),
         "rows":rows}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k!="rows"},indent=2))
