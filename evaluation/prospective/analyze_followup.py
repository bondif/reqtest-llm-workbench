"""Reconstruct the post-hoc fixture probe and classify observable log patterns."""
from __future__ import annotations
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import re
from statistics import mean
import argparse
from analyze import load, sha

HTTP500 = re.compile(r"(?:\b500 (?:server error|internal server error)|<Response \[500\]>|\bassert 500 ==)",re.I)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent",required=True,type=Path)
    args=p.parse_args()
    parent=args.parent
    out=parent/"followup"
    base=[load(path) for path in sorted((parent/"executions").glob("*.json"))]
    log_patterns={
        "http_500":HTTP500,
        "http_404":re.compile(r"(?:\b404 (?:client error|not found)|<Response \[404\]>|\bassert 404 ==)", re.I),
        "http_400_or_422":re.compile(r"(?:\b(?:400|422) (?:client error|bad request|unprocessable entity)|<Response \[(?:400|422)\]>|\bassert (?:400|422) ==)", re.I),
        "setup_or_collection_assertion":re.compile(r"(?:ERROR at setup|ERROR collecting)[\s\S]*?AssertionError",re.I),
        "requests_http_error":re.compile(r"requests\.exceptions\.HTTPError"),
        "key_error":re.compile(r"^E\s+KeyError",re.M),
    }
    matches={}
    for name,pattern in log_patterns.items():
        rows=[r for r in base if not r["reference"]["strict_pass"] and pattern.search(r["reference"].get("output",""))]
        matches[name]={"count":len(rows),"by_wording":dict(Counter(r["wording"] for r in rows)),
                       "by_service":dict(Counter(r["service"] for r in rows)),"ids":[r["id"] for r in rows]}
    (parent/"reference-log-patterns.json").write_text(json.dumps(matches,indent=2)+"\n",encoding="utf-8")
    plan=load(out/"frozen-plan.json")
    rows=[]
    for item in plan["schedule"]:
        generation=load(out/"generations"/(item["id"]+".json"))
        result=load(out/"executions"/(item["id"]+".json"))
        assert all(generation[k]==v for k,v in item.items())
        assert sha(generation["prompt"])==item["prompt_sha256"]==result["prompt_sha256"]
        assert sha(generation["source"])==result["source_sha256"]
        ref=result["reference"]
        strict=ref["strict_pass"]
        observed=bool(ref["assertion_observed"]) and strict
        kills=sum(m["assertion_failure"] for m in result["mutants"]) if observed else 0
        rows.append({**{k:item[k] for k in ("id","strategy","case_id","model","repeat")},
                     "strict":strict,"observed":observed,"kills":kills,"score":kills/result["listed_mutants"],
                     "status":ref["status"],"http500":bool(HTTP500.search(ref.get("output","")))})
    def stats(rs):
        return {"n":len(rs),"strict":sum(r["strict"] for r in rs),"observed":sum(r["observed"] for r in rs),
                "kills":sum(r["kills"] for r in rs),"score":mean(r["score"] for r in rs),
                "http500":sum(r["http500"] for r in rs),"status":dict(Counter(r["status"] for r in rs))}
    arms=("fresh_basic","fixture_ids")
    metrics={a:stats([r for r in rows if r["strategy"]==a]) for a in arms}
    models={m:{a:stats([r for r in rows if r["strategy"]==a and r["model"]==m]) for a in arms}
            for m in sorted({r["model"] for r in rows})}
    buckets=defaultdict(list)
    for r in rows:buckets[(r["strategy"],r["case_id"])].append(r["score"])
    intents=sorted({r["case_id"] for r in rows})
    diffs={i:mean(buckets[("fixture_ids",i)])-mean(buckets[("fresh_basic",i)]) for i in intents}
    rng=random.Random(34676)
    samples=sorted(mean(diffs[i] for i in rng.choices(intents,k=len(intents))) for _ in range(10000))
    summary={"planned":48,"evaluated":len(rows),"arms":metrics,"models":models,
             "difference":mean(diffs.values()),"interval_95":[samples[249],samples[9749]],
             "intent_differences":diffs,"rows":rows}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="rows"},indent=2))

if __name__=="__main__":main()
