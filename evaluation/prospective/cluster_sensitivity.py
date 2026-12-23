"""Post hoc cluster sensitivity analyses; original frozen scores stay unchanged."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean
import warnings

HERE=Path(__file__).resolve().parent


def summarize_contrast(diffs, services):
    ids=sorted(diffs)
    vals={i:Fraction(diffs[i]).limit_denominator(100000) for i in ids}

    def estimate(subset, signed):
        strata=defaultdict(list)
        for intent in subset:
            strata[services[intent]].append(vals[intent]*signed[intent])
        return mean(mean(v) for v in strata.values())

    unit={i:1 for i in ids}
    observed=estimate(ids,unit)
    distribution=[estimate(ids,dict(zip(ids,signs))) for signs in product((-1,1),repeat=len(ids))]
    count=sum(abs(x)>=abs(observed) for x in distribution)
    loo={i:float(estimate([j for j in ids if i!=j],unit)) for i in ids}
    return {"difference":float(observed),"per_intent":{i:float(vals[i]) for i in ids},
            "sign_assignments":len(distribution),"two_sided_extreme":count,
            "p_exact":count/len(distribution),"leave_one_out":loo,
            "leave_one_out_range":[min(loo.values()), max(loo.values())]}


def holm(results):
    ordered=sorted(results,key=lambda k:results[k]["p_exact"])
    adjusted=0
    for pos,k in enumerate(ordered):
        adjusted=max(adjusted,min(1,results[k]["p_exact"]*(len(ordered)-pos)))
        results[k]["p_holm"]=adjusted


def fit_mixed(rows):
    import numpy as np
    import pandas as pd
    import scipy
    import statsmodels
    import statsmodels.formula.api as smf

    df=pd.DataFrame(rows)
    formula="score ~ C(wording, Treatment('vague')) + C(strategy, Treatment('basic')) + C(model, Treatment('openai/gpt-oss-20b'))"
    model=smf.mixedlm(formula,df,groups=df["service"],re_formula="1",vc_formula={"intent":"0 + C(case_id)"})
    attempts=[]
    result=None
    for method in ("lbfgs","powell"):
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            try:
                candidate=model.fit(reml=True,method=method,maxiter=1000,disp=False)
                attempts.append({"method":method,"converged":bool(candidate.converged),"warnings":list(dict.fromkeys(str(w.message) for w in captured))})
                result=candidate
                if candidate.converged:
                    break
            except Exception as exc:
                attempts.append({"method":method,"error":type(exc).__name__+": "+str(exc),
                                 "warnings":list(dict.fromkeys(str(w.message) for w in captured))})
    if result is None:
        raise RuntimeError(attempts)
    return {"formula":formula,"estimation":"REML linear mixed model; random intercepts for service and intent nested within service",
            "n":len(df),"services":df.service.nunique(),"intents":df.case_id.nunique(),"attempts":attempts,
            "converged":bool(result.converged),"fixed_effects":{k:float(v) for k,v in result.fe_params.items()},
            "service_variance":float(result.cov_re.iloc[0,0]),"nested_intent_variance":float(result.vcomp[0]),
            "residual_variance":float(result.scale),"versions":{"statsmodels":statsmodels.__version__,"numpy":np.__version__,"pandas":pd.__version__,"scipy":scipy.__version__}}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--skip-mixed",action="store_true")
    args=p.parse_args()
    parent=args.parent
    args.out.mkdir(parents=True,exist_ok=True)
    summary=json.loads((parent/"summary.json").read_text(encoding="utf-8"))
    follow=json.loads((parent/"followup/summary.json").read_text(encoding="utf-8"))
    cases=json.loads((HERE/"cases.json").read_text(encoding="utf-8"))["cases"]
    services={c["id"]:c["service"] for c in cases}
    plan=json.loads((parent/"frozen-plan.json").read_text(encoding="utf-8"))
    rows=[]
    for item in plan["schedule"]:
        record=json.loads((parent/"executions"/(item["id"]+".json")).read_text(encoding="utf-8"))
        ref=record["reference"]
        score=Fraction(sum(m["assertion_failure"] for m in record["mutants"]),record["listed_mutants"]) if ref["strict_pass"] and ref["assertion_observed"] else Fraction(0)
        rows.append({**{k:item[k] for k in ("id","case_id","model","strategy","wording","repeat")},
                     "service":services[item["case_id"]],"score":float(score),"strict":ref["strict_pass"],
                     "trace_marker":record["static"]["trace_id_present"]})
    assert len(rows)==384
    arms=["basic","published_prompt","traceable","contract"]
    tests={}
    for left,right in combinations(arms,2):
        d={i:mean(Fraction(r["score"]) for r in rows if r["case_id"]==i and r["strategy"]==right)-
              mean(Fraction(r["score"]) for r in rows if r["case_id"]==i and r["strategy"]==left) for i in services}
        tests[right+"_minus_"+left]=summarize_contrast(d,services)
    for name in ("precise_minus_vague","120b_minus_20b"):
        tests[name]=summarize_contrast(summary["contrasts"][name]["per_intent"],services)
    holm(tests)
    repeat=defaultdict(list)
    for r in rows:
        repeat[(r["case_id"],r["model"],r["strategy"],r["wording"])].append(r["score"])
    pattern=Counter(",".join(str(x) for x in sorted(v)) for v in repeat.values())
    markers=Counter((str(r["trace_marker"]).lower(),str(r["strict"]).lower()) for r in rows if r["strategy"] in {"traceable","contract"})
    output={"primary_archive_sha256":__import__("hashlib").sha256((parent/"summary.json").read_bytes()).hexdigest(),
            "design":"Exact two-sided paired sign-flip of intent averages, conditional on symmetric/exchangeable signs; equal service weighting; post hoc exploratory; Holm across six prompt pair contrasts plus wording and model.",
            "contrasts":tests,"fixture_followup":summarize_contrast(follow["intent_differences"],services),
            "repeat_distinct_counts":dict(Counter(str(len(set(v))) for v in repeat.values())),
            "repeat_sorted_score_patterns":dict(sorted(pattern.items())),
            "trace_marker_strict_table":{"marker_"+k[0]+"_gate_"+k[1]:v for k,v in markers.items()}}
    if not args.skip_mixed:output["mixed_effects"]=fit_mixed(rows)
    (args.out/"cluster-sensitivity.json").write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")
    for k,v in tests.items():print(k,round(v["difference"]*100,2),v["p_exact"],v["p_holm"],[round(x*100,2) for x in v["leave_one_out_range"]])
    print("followup",output["fixture_followup"])
    print("repeat",output["repeat_distinct_counts"],"marker",output["trace_marker_strict_table"])
    if "mixed_effects" in output:print(json.dumps(output["mixed_effects"],indent=2))


if __name__=="__main__":main()
