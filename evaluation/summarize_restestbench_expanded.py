from __future__ import annotations
import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARMS = ("reqtest_contract20", "reqtest_traceable20")


def sha(path: Path):
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def wilson(successes: int, n: int, z: float = 1.959963984540054):
    if not n:
        return [None, None]
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    half = z*((p*(1-p)/n + z*z/(4*n*n))**0.5)/den
    return [max(0.0, center-half), min(1.0, center+half)]


def load_arm(base: Path, arm: str, service: str):
    folder = base / arm / service
    ev = json.loads((folder/"evaluation_results.json").read_text(encoding="utf-8"))
    exe = json.loads((folder/"execution_results.json").read_text(encoding="utf-8"))
    gen = json.loads((folder/"generation_manifest.json").read_text(encoding="utf-8"))
    execution = {}
    for result in exe.get("results", []):
        key = (result.get("requirement_id"), result.get("execution_context"))
        execution[key] = result
    cases = {}
    for item in ev.get("requirements", []):
        rid = int(item["requirement_id"])
        valid = item.get("valid_test", {})
        listed = int(item.get("num_mutants", 0))
        passed = bool(valid.get("passes_on_valid", False))
        killed = sorted(int(x) for x in valid.get("mutants_killed", [])) if passed else []
        # The evaluator records the outcome class for each mutant tested by the
        # valid test. Use those classifications for the comparable attempt
        # count; execution JSON may be deliberately scoped to a replayed case.
        executed = len(killed) + len(valid.get("mutants_survived", []))
        cases[rid] = {
            "valid_pass": passed,
            "mutants_listed": listed,
            "mutants_attempted": executed,
            "mutants_killed": len(killed),
            "mutant_ids_killed": killed,
            "kill_rate_over_listed": len(killed)/listed if listed else None,
            "kill_rate_if_valid_test_passes": len(killed)/executed if executed else None,
            "valid_duration_ms": execution.get((rid, "valid"), {}).get("duration_ms"),
            "execution_outcomes": {
                context: {"passed": row.get("passed"), "duration_ms": row.get("duration_ms"),
                          "return_code": row.get("return_code")}
                for (case_id, context), row in execution.items() if case_id == rid
            },
        }
    gen_cost = sum(float(x.get("generation_cost") or 0) for x in gen.get("tests", []))
    source_dir = folder / "generated_tests"
    sources = {str(p.relative_to(source_dir)).replace("\\", "/"): sha(p)
               for p in sorted([*source_dir.rglob("test_api.py"), *source_dir.rglob("test.py")])}
    audits = []
    for p in sorted(source_dir.rglob("test_api.contract.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        audits.append({"path":str(p.relative_to(source_dir)).replace("\\", "/"),
                       "sha256":sha(p), "initial_findings":len(obj.get("initial_findings", [])),
                       "repair_attempts":int(obj.get("repair_attempts",0)),
                       "remaining_findings":len(obj.get("remaining_findings", [])),
                       "spec_source":obj.get("retrieval",{}).get("spec_source"),
                       "cached_spec_sha256":obj.get("retrieval",{}).get("cached_spec_sha256"),
                       "runtime_spec_sha256":obj.get("retrieval",{}).get("runtime_spec_sha256")})
    return {"arm":arm,"cases":cases,"valid_passes":sum(c["valid_pass"] for c in cases.values()),
            "requirements":len(cases),"mutants_listed":sum(c["mutants_listed"] for c in cases.values()),
            "mutants_attempted":sum(c["mutants_attempted"] for c in cases.values()),
            "mutants_killed":sum(c["mutants_killed"] for c in cases.values()),
            "generation_cost_usd":round(gen_cost,10),
            "generation_manifest_sha256":sha(folder/"generation_manifest.json"),
            "evaluation_sha256":sha(folder/"evaluation_results.json"),
            "execution_sha256":sha(folder/"execution_results.json"),
            "generated_source_sha256":sources,"contract_audits":audits}


def analyze(base: Path, sample_path: Path, service: str, include_golden: bool = False):
    sample=json.loads(sample_path.read_text(encoding="utf-8"))
    arm_names=(*ARMS, "golden_tests") if include_golden else ARMS
    arms={arm:load_arm(base,arm,service) for arm in arm_names}
    ids=sorted(set(arms[ARMS[0]]["cases"]) & set(arms[ARMS[1]]["cases"]))
    if len(ids) != len(sample["requirements"]):
        raise ValueError(f"Expected {len(sample['requirements'])} paired cases, found {len(ids)}")
    paired=[]
    differences=[]
    for rid in ids:
        a=arms[ARMS[0]]["cases"][rid]; b=arms[ARMS[1]]["cases"][rid]
        den=max(a["mutants_listed"],b["mutants_listed"])
        d=(a["mutants_killed"]-b["mutants_killed"])/den if den else 0
        differences.append(d)
        row={"requirement_id":rid,"mutant_count":den,
             "contract":a,"traceable":b,"kill_rate_difference_contract_minus_traceable":d,
             "valid_pass_outcome":"win" if a["valid_pass"] and not b["valid_pass"] else "loss" if b["valid_pass"] and not a["valid_pass"] else "tie"}
        if include_golden:
            row["golden_tests"]=arms["golden_tests"]["cases"].get(rid)
        paired.append(row)
    rng=random.Random(20261010); n=len(ids); means=[]
    for _ in range(10000):
        means.append(sum(differences[rng.randrange(n)] for _ in range(n))/n)
    means.sort()
    def rate(arm):
        return arm["mutants_killed"]/arm["mutants_listed"] if arm["mutants_listed"] else None
    interval=[means[int(.025*10000)],means[int(.975*10000)-1]]
    contract=arms[ARMS[0]]; traceable=arms[ARMS[1]]
    criterion_met=(interval[0] > 0 and contract["valid_passes"]/contract["requirements"] >= traceable["valid_passes"]/traceable["requirements"])
    interpretation=("The predeclared narrow workflow-advantage criterion is met in this sample; this does not prove field-wide originality."
                    if criterion_met else
                    "The predeclared narrow workflow-advantage criterion is not met in this sample; this supports neither superiority nor field-wide inferiority.")
    out={"study":f"RESTestBench {service} contract-vs-traceable paired extension",
         "protocol_sha256":sample["protocol_sha256"],"sample_sha256":sha(sample_path),
         "model":"openai/gpt-oss-20b via Groq","temperature":0,"sampled_requirements":ids,
         "arms":{k:{"valid_passes":v["valid_passes"],"requirements":v["requirements"],
                    "valid_pass_rate":v["valid_passes"]/v["requirements"],
                    "valid_pass_wilson_95":wilson(v["valid_passes"],v["requirements"]),
                    "mutants_listed":v["mutants_listed"],"mutants_attempted":v["mutants_attempted"],
                    "mutants_killed":v["mutants_killed"],"mutation_score_over_listed":rate(v),
                    "conditional_mutation_score":v["mutants_killed"]/v["mutants_attempted"] if v["mutants_attempted"] else None,
                    "generation_cost_usd":v["generation_cost_usd"],
                    "generation_manifest_sha256":v["generation_manifest_sha256"],
                    "evaluation_sha256":v["evaluation_sha256"],"execution_sha256":v["execution_sha256"],
                    "generated_source_sha256":v["generated_source_sha256"],"contract_audits":v["contract_audits"]}
                 for k,v in arms.items()},
         "paired":{"valid_pass_wins_ties_losses":{
                       "contract_wins":sum(x["valid_pass_outcome"]=="win" for x in paired),
                       "ties":sum(x["valid_pass_outcome"]=="tie" for x in paired),
                       "contract_losses":sum(x["valid_pass_outcome"]=="loss" for x in paired)},
                    "mean_requirement_clustered_kill_rate_difference_contract_minus_traceable":sum(differences)/n,
                    "bootstrap_95_percentile_interval":interval,
                    "bootstrap_resamples":10000,"bootstrap_seed":20261010,
                    "note":"Requirement is the cluster unit. Invalid-on-valid cases contribute zero to mutation score over listed mutants; conditional score is reported separately."},
         "per_requirement":paired,
         "interpretation":interpretation}
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--results-dir',type=Path,default=ROOT/'results/restestbench-expanded-18')
    p.add_argument('--sample',type=Path,default=ROOT/'results/restestbench-expanded-sample-18.json')
    p.add_argument('--out',type=Path,default=ROOT/'results/restestbench-expanded-18-summary.json')
    p.add_argument('--service',default='fastapi')
    p.add_argument('--include-golden',action='store_true',help='Also summarize RESTestBench golden_tests; paired analysis remains contract vs traceable')
    a=p.parse_args(); result=analyze(a.results_dir,a.sample,a.service,a.include_golden)
    a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'out':str(a.out),'arms':{k:{'valid':v['valid_passes'],'requirements':v['requirements'],'killed':v['mutants_killed'],'listed':v['mutants_listed'],'cost_usd':v['generation_cost_usd']} for k,v in result['arms'].items()},'difference':result['paired']['mean_requirement_clustered_kill_rate_difference_contract_minus_traceable'],'ci':result['paired']['bootstrap_95_percentile_interval']},indent=2))

if __name__=='__main__':
    main()
