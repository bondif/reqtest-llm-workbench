"""Run-aware synthesis for the frozen two-run GHL-inspired Req2Test study.

The bootstrap resamples generation runs first, then paired requirements within
language. With only two runs its interval is descriptive and must not be used as
a confirmatory population-level claim.
"""
from __future__ import annotations
import argparse
import json
import random
from pathlib import Path

LANGUAGES = ("java", "php")
ARMS = ("traceable", "rag", "ghl")
METRICS = ("reference_token_f1", "evidence_support", "schema_valid_rate", "latency_seconds")
DATASET_SHA = "62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81"


def read_report(path: Path, language: str, arm: str):
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data.get("metadata", {})
    if (meta.get("language") != language or meta.get("strategy") != arm
            or meta.get("seed") != 29 or meta.get("dataset_sha256") != DATASET_SHA
            or not str(meta.get("model", "")).startswith("openai/gpt-oss-120b")):
        raise ValueError(f"Unexpected experiment metadata: {path}")
    if len(data.get("items", [])) != 200:
        raise ValueError(f"Expected 200 records in {path}")
    items = {str(row["id"]): row for row in data["items"]}
    if len(items) != 200:
        raise ValueError(f"Duplicate/missing IDs in {path}")
    return data, items


def paired_differences(a, b, metric):
    if set(a) != set(b):
        raise ValueError(f"Case ID sets differ for {metric}")
    out=[]
    for cid in sorted(a):
        x,y=a[cid],b[cid]
        if x.get("requirement") != y.get("requirement") or x.get("reference_test") != y.get("reference_test"):
            raise ValueError(f"Requirement/reference differs for case {cid}")
        xv=x.get("metrics",{}).get(metric); yv=y.get("metrics",{}).get(metric)
        if xv is None or yv is None: raise ValueError(f"Missing {metric} for case {cid}")
        out.append(float(yv)-float(xv))
    return out


def _mean(xs): return sum(xs)/len(xs)

def analyze(root: Path, replicates=10000, seed=73):
    runs=[]
    for run_name, base in (("run1", root/"req2test-expanded-200"), ("run2", root/"ghl-repeat2")):
        reports={}
        for lang in LANGUAGES:
            for arm in ARMS:
                path=(base/f"{lang}"/f"{arm}.evaluation.json") if run_name=="run2" else (root/f"req2test-expanded-200-{lang}"/f"{arm}.evaluation.json")
                reports[(lang,arm)] = read_report(path,lang,arm)
        runs.append({"name":run_name,"reports":reports})
    comparisons={}
    for comparator in ("traceable","rag"):
        per_run=[]
        for run in runs:
            vals={}
            for metric in METRICS:
                lang_means={}
                for lang in LANGUAGES:
                    ad=run["reports"][(lang,comparator)][1]
                    bd=run["reports"][(lang,"ghl")][1]
                    lang_means[lang]=_mean(paired_differences(ad,bd,metric))
                vals[metric]={"equal_language_mean":_mean(list(lang_means.values())),"language_means":lang_means}
            per_run.append({"run":run["name"],"metrics":vals})
        hierarchical={}
        rng=random.Random(seed)
        for metric in METRICS:
            estimates=[]
            for _ in range(replicates):
                run_estimates=[]
                for _r in range(len(runs)):
                    run=runs[rng.randrange(len(runs))]
                    lm=[]
                    for lang in LANGUAGES:
                        a=run["reports"][(lang,comparator)][1]; b=run["reports"][(lang,"ghl")][1]
                        diffs=paired_differences(a,b,metric)
                        lm.append(_mean([diffs[rng.randrange(len(diffs))] for _ in diffs]))
                    run_estimates.append(_mean(lm))
                estimates.append(_mean(run_estimates))
            estimates.sort()
            all_run_means=[x["metrics"][metric]["equal_language_mean"] for x in per_run]
            hierarchical[metric]={"two_run_mean":_mean(all_run_means),"hierarchical_bootstrap_95_ci":[estimates[int(.025*(replicates-1))],estimates[int(.975*(replicates-1))]],"per_run_equal_language_means":all_run_means,"direction_consistent":all(v<0 for v in all_run_means) or all(v>0 for v in all_run_means)}
        comparisons[f"ghl_minus_{comparator}"]={"per_run":per_run,"two_run_hierarchical":hierarchical}
    within={}
    for lang in LANGUAGES:
        within[lang]={}
        for arm in ARMS:
            a=runs[0]["reports"][(lang,arm)][1]; b=runs[1]["reports"][(lang,arm)][1]
            delta=paired_differences(a,b,"reference_token_f1")
            within[lang][arm]={"mean_run2_minus_run1_reference_f1":_mean(delta),"fraction_cases_run2_higher":sum(d>0 for d in delta)/len(delta),"exact_ties":sum(d==0 for d in delta),"n":len(delta)}
    summary={}
    for run in runs:
        summary[run["name"]]={}
        for lang in LANGUAGES:
            summary[run["name"]][lang]={}
            for arm in ARMS:
                rep=run["reports"][(lang,arm)][0]
                summary[run["name"]][lang][arm]={"metrics":rep["summary"],"inference_cost_usd":sum(float(row.get("meta",{}).get("estimated_cost_usd") or 0) for row in rep["items"])}
    return {"status":"exploratory run-sensitivity analysis; two generation runs on the same 400 requirements do not provide an untouched replication","dataset_sha256":DATASET_SHA,"model":"openai/gpt-oss-120b via Groq","seed":29,"n_per_language_per_run":200,"bootstrap_replicates":replicates,"bootstrap_seed":seed,"per_run_summary":summary,"condition_comparisons":comparisons,"within_condition_repeatability_reference_f1":within,"limits":["Only two generations per condition; run-level uncertainty is poorly estimated.","Same requirement set and one public synthetic dataset; not an independent benchmark replication.","Reference-token F1 and other Req2Test outcomes are structural/lexical proxies, not semantic correctness.","No conclusion from this analysis establishes superiority or originality."]}


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,default=Path("results")); ap.add_argument("--out",type=Path,default=Path("results/ghl-repeatability.json")); ap.add_argument("--bootstrap",type=int,default=10000); ap.add_argument("--seed",type=int,default=20261011); a=ap.parse_args()
    result=analyze(a.root,a.bootstrap,a.seed); a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(result,indent=2),encoding="utf-8"); print(json.dumps({"out":str(a.out),"run_count":2,"cases_per_language_per_run":200},indent=2))
if __name__=="__main__": main()
