"""Rebuild prospective diagnostic results and a deterministic blinded review packet."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(rows):
    complete = [r for r in rows if r["evaluated"]]
    def count(key):
        return sum(bool(r[key]) for r in complete)
    status = dict(Counter(r["status"] for r in rows))
    passes = [r for r in complete if r["strict"]]
    assertions = [r for r in passes if r["observed"]]
    structural = [r for r in complete if r["static_assertion"] and r["test_functions"]]
    return {
        "planned": len(rows), "generated": sum(r["attempted"] for r in rows), "evaluated": len(complete),
        "syntax": count("syntax"), "test_functions": count("test_functions"), "static_assertion": count("static_assertion"),
        "trace_marker": count("trace_marker"), "exit_zero": count("exit_zero"), "strict": len(passes),
        "observed": len(assertions), "positive": count("positive"), "full": count("full"),
        "structure_and_test": len(structural), "structural_failed_strict": sum(not r["strict"] for r in structural),
        "strict_without_observed": len(passes)-len(assertions),
        "observed_without_kill": sum(not r["positive"] for r in assertions),
        "assertion_kills": sum(r["assertion_kills"] for r in complete),
        "all_process_failures": sum(r["process_failures"] for r in complete),
        "score": mean(r["score"] for r in rows),
        "process_score": mean(r["process_score"] for r in rows),
        "score_among_executed_with_assertion": mean(r["score"] for r in assertions) if assertions else None,
        "status": status,
        "mutant_status": dict(Counter(status for r in complete for status in r["mutant_status"])),
    }


def contrast(rows, predicate_a, predicate_b, draws):
    groups = []
    for predicate in (predicate_a, predicate_b):
        buckets = defaultdict(list)
        for r in rows:
            if predicate(r):
                buckets[r["case_id"]].append(r["score"])
        groups.append({k: mean(v) for k,v in buckets.items()})
    assert groups[0].keys() == groups[1].keys()
    diffs = {k: groups[0][k]-groups[1][k] for k in groups[0]}
    values = sorted(mean(diffs[k] for k in sample) for sample in draws)
    return {"difference": mean(diffs.values()), "interval_95": [values[249], values[9749]], "intents": len(diffs),
            "per_intent": diffs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--allow-incomplete", action="store_true")
    args = parser.parse_args()
    out = args.out
    plan = load(out / "frozen-plan.json")
    cases = {case["id"]: case for case in load(HERE/"cases.json")["cases"]}
    rows, sources = [], {}
    for item in plan["schedule"]:
        path = out/"generations"/(item["id"]+".json")
        ep = out/"executions"/path.name
        row = {k:item[k] for k in ("id", "case_id", "strategy", "model", "wording", "repeat")}
        row.update(service=cases[item["case_id"]]["service"], attempted=path.exists(), evaluated=ep.exists(),
                   status="unattempted", syntax=False, test_functions=False, static_assertion=False, trace_marker=False,
                   exit_zero=False, strict=False, observed=False, positive=False, full=False, assertion_kills=0,
                   process_failures=0, score=0.0, process_score=0.0, mutant_status=[])
        if path.exists():
            gen = load(path)
            assert all(gen[k] == v for k,v in item.items()) and sha(gen["prompt"]) == item["prompt_sha256"]
            sources[item["id"]] = gen["source"]
            row["status"] = "execution_pending"
            if ep.exists():
                result = load(ep)
                assert result["prompt_sha256"] == item["prompt_sha256"] and result["source_sha256"] == sha(gen["source"])
                assert all(result[k] == item[k] for k in ("id", "case_id", "strategy", "model", "wording", "repeat"))
                st, ref, mutants = result["static"], result["reference"], result["mutants"]
                n = len(cases[item["case_id"]]["mutants"])
                if ref["strict_pass"]:
                    assert len(mutants) == n
                else:
                    assert not mutants
                strict = ref["strict_pass"]
                observed = strict and bool(ref["assertion_observed"])
                kills = sum(m["assertion_failure"] for m in mutants) if observed else 0
                process = sum(m.get("returncode") not in (0, None) for m in mutants)
                row.update(status=ref["status"] if gen["generation_status"] == "returned" else "provider_error",
                           syntax=st["syntax_valid"], test_functions=bool(st["test_functions"]),
                           static_assertion=bool(st["assertion_sites"]), trace_marker=st["trace_id_present"],
                           exit_zero=ref.get("returncode") == 0, strict=strict, observed=observed, positive=kills>0,
                           full=kills==n, assertion_kills=kills, process_failures=process, score=kills/n,
                           process_score=process/n, mutant_status=[m["status"] for m in mutants])
        rows.append(row)
    total = summarize(rows)
    if total["evaluated"] != total["planned"] and not args.allow_incomplete:
        raise SystemExit("Frozen plan is incomplete; use --allow-incomplete for progress only")
    rng = random.Random(34673)
    strata = [[k for k,c in cases.items() if c["service"]==service] for service in sorted({c["service"] for c in cases.values()})]
    draws = [sum((rng.choices(ids, k=len(ids)) for ids in strata), []) for _ in range(10000)]
    arms = sorted({r["strategy"] for r in rows})
    models = sorted({r["model"] for r in rows})
    wordings = sorted({r["wording"] for r in rows})
    service_names = sorted({r["service"] for r in rows})
    repeats = defaultdict(list)
    for r in rows:
        repeats[(r["case_id"], r["model"], r["wording"], r["strategy"])].append(r["score"])
    summary = {"complete":total["planned"]==total["evaluated"], "total":total,
               "by_arm":{a:summarize([r for r in rows if r["strategy"]==a]) for a in arms},
               "by_model":{m:summarize([r for r in rows if r["model"]==m]) for m in models},
               "by_wording":{w:summarize([r for r in rows if r["wording"]==w]) for w in wordings},
               "by_service":{s:summarize([r for r in rows if r["service"]==s]) for s in service_names},
               "cells":[{"model":m,"wording":w,"strategy":a,**summarize([r for r in rows if r["model"]==m and r["wording"]==w and r["strategy"]==a])}
                        for m in models for w in wordings for a in arms],
               "service_cells":[{"service":s,"model":m,"wording":w,"strategy":a,
                                  **summarize([r for r in rows if r["service"]==s and r["model"]==m and r["wording"]==w and r["strategy"]==a])}
                                for s in service_names for m in models for w in wordings for a in arms],
               "repeat_groups":len(repeats), "varying_repeat_groups":sum(len(set(v))>1 for v in repeats.values()),
               "mean_within_group_sd":mean(stdev(v) for v in repeats.values()),
               "contrasts":{}}
    if summary["complete"]:
        for arm in arms:
            if arm != "basic":
                summary["contrasts"][arm+"_minus_basic"] = contrast(rows,lambda r:r["strategy"]==arm,lambda r:r["strategy"]=="basic",draws)
        summary["contrasts"]["contract_minus_traceable"] = contrast(rows,lambda r:r["strategy"]=="contract",lambda r:r["strategy"]=="traceable",draws)
        summary["contrasts"]["precise_minus_vague"] = contrast(rows,lambda r:r["wording"]=="precise",lambda r:r["wording"]=="vague",draws)
        summary["contrasts"]["120b_minus_20b"] = contrast(rows,lambda r:r["model"]== "openai/gpt-oss-120b",lambda r:r["model"]=="openai/gpt-oss-20b",draws)
        for model in models:
            for arm in arms:
                if arm != "basic":
                    summary["contrasts"][model.split("-")[-1]+"_"+arm+"_minus_basic"] = contrast(
                        rows, lambda r:r["model"]==model and r["strategy"]==arm,
                        lambda r:r["model"]==model and r["strategy"]=="basic",draws)
    output = out / ("summary.json" if summary["complete"] else "progress.json")
    output.write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"total":total,"by_arm":summary["by_arm"],"contrasts":summary["contrasts"]},indent=2))
    if not summary["complete"]:
        return
    with (out/"scores.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    # Review packet: one uniformly selected repeat per intent/wording/condition/model.
    # Redact the exact explicit metadata comment; other code may still suggest an arm.
    rng = random.Random(34674)
    sampled=[]
    for group in sorted(repeats):
        case_id,model,wording,arm=group
        repeat=rng.choice((1,2,3))
        row=next(r for r in rows if (r["case_id"],r["model"],r["wording"],r["strategy"],r["repeat"])==(*group,repeat))
        sampled.append(row)
    rng.shuffle(sampled)
    import re
    packet, key = [], []
    for index,row in enumerate(sampled,1):
        anonymous=f"P{index:03d}"
        source=re.sub(r"(?im)^\s*#\s*requirement[_ ]id\s*:\s*[^\n]+\n?", "", sources[row["id"]])
        packet.append({"anonymous_id":anonymous,"service":row["service"],"requirement":cases[row["case_id"]][row["wording"]],
                       "source":source,"oracle_correctness":"","unsupported_behavior":"","ambiguous":"","notes":""})
        key.append({"anonymous_id":anonymous,"generation_id":row["id"]})
    with (out/"review-packet.csv").open("w", encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(packet[0]));writer.writeheader();writer.writerows(packet)
    (out/"review-key.json").write_text(json.dumps(key,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
