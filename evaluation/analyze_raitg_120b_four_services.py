"""Requirement-stratified 120B matched comparison across all four RAITG apps."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/raitg-four-service-120b"
RAITG = ROOT / "data/cache/TestCaseGen_Research"
OUT = RESULT
SERVICES = ("fastapi-task-manager", "fastapi-restful", "httpbin", "flaskr")
APPS = {"fastapi-task-manager": ("sut4_fastapi_task_manager", 54),
        "fastapi-restful": ("sut2_fastapi_restful", 46),
        "httpbin": ("sut1_httpbin", 161), "flaskr": ("sut3_flaskr", 32)}
ARMS = ("reqtest_traceable", "raitg_gptoss_reqonly", "raitg_gptoss_full",
        "raitg_published_reqonly", "raitg_published_full")
BOOTSTRAPS = 10000
SEED = 20261011


def load_records():
    requirements_all = json.loads((RAITG / "datasets/combined.json").read_text(encoding="utf-8"))
    summary = json.loads((RESULT / "summary.json").read_text(encoding="utf-8"))
    data = {}
    for service in SERVICES:
        requirements = [r for r in requirements_all if r["target_app"] == service]
        sut, mutant_count = APPS[service]
        valid = {arm: set(summary["arms"][arm][service]["valid_requirement_ids"]) for arm in ARMS}
        killed_by_req = {arm: {r["id"]: 0 for r in requirements} for arm in ARMS}
        for arm in ARMS:
            with (RESULT / f"mutants-{service}-{arm}.csv").open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row["killed"] != "1":
                        continue
                    text = row["failing_tests"].casefold()
                    for req in requirements:
                        if f"test_{req['id'].lower()}.py" in text:
                            killed_by_req[arm][req["id"]] += 1
        data[service] = {}
        for req in requirements:
            data[service][req["id"]] = {}
            for arm in ARMS:
                k = killed_by_req[arm][req["id"]]
                data[service][req["id"]][arm] = {
                    "valid": int(req["id"] in valid[arm]), "killed": k,
                    "score": k / mutant_count}
        if len(requirements) != summary["services"][service]["requirements"]:
            raise RuntimeError(f"Requirement count mismatch for {service}")
    return data, summary


def bootstrap(data, candidate: str, baseline: str):
    score_diff = {s: [data[s][r][candidate]["score"] - data[s][r][baseline]["score"] for r in data[s]]
                  for s in SERVICES}
    valid_diff = {s: [data[s][r][candidate]["valid"] - data[s][r][baseline]["valid"] for r in data[s]]
                  for s in SERVICES}
    rng = random.Random(SEED)
    boot_score, boot_valid = [], []
    for _ in range(BOOTSTRAPS):
        scores, valids = [], []
        for service in SERVICES:
            n = len(score_diff[service])
            ix = [rng.randrange(n) for _ in range(n)]
            scores.append(sum(score_diff[service][i] for i in ix) / n)
            valids.append(sum(valid_diff[service][i] for i in ix) / n)
        boot_score.append(sum(scores) / len(scores))
        boot_valid.append(sum(valids) / len(valids))
    boot_score.sort(); boot_valid.sort()
    flat = [x for s in SERVICES for x in score_diff[s]]
    return {"candidate": candidate, "baseline": baseline,
            "equal_service_mean_requirement_mutant_score_difference": sum(
                sum(score_diff[s]) / len(score_diff[s]) for s in SERVICES) / len(SERVICES),
            "score_95_percentile_ci": [boot_score[int(.025 * BOOTSTRAPS)], boot_score[int(.975 * BOOTSTRAPS)]],
            "equal_service_validity_rate_difference": sum(sum(valid_diff[s]) / len(valid_diff[s])
                                                            for s in SERVICES) / len(SERVICES),
            "validity_95_percentile_ci": [boot_valid[int(.025 * BOOTSTRAPS)], boot_valid[int(.975 * BOOTSTRAPS)]],
            "requirement_win_tie_loss": [sum(v > 0 for v in flat), sum(v == 0 for v in flat), sum(v < 0 for v in flat)],
            "per_service": {s: {"score_difference": sum(score_diff[s]) / len(score_diff[s]),
                                "validity_difference": sum(valid_diff[s]) / len(valid_diff[s])}
                            for s in SERVICES}}


def main():
    data, summary = load_records()
    with (OUT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ("service", "requirement_id", "arm", "valid_on_original", "named_mutants_killed",
                  "requirement_mutant_score")
        writer = csv.DictWriter(fh, fieldnames=fields); writer.writeheader()
        for service in SERVICES:
            for req, arm_results in data[service].items():
                for arm, values in arm_results.items():
                    writer.writerow({"service": service, "requirement_id": req, "arm": arm,
                                     "valid_on_original": values["valid"],
                                     "named_mutants_killed": values["killed"],
                                     "requirement_mutant_score": values["score"]})
    arm_summary = {}
    for arm in ARMS:
        arm_summary[arm] = {s: {
            "requirements": len(data[s]),
            "valid": sum(data[s][r][arm]["valid"] for r in data[s]),
            "valid_rate": sum(data[s][r][arm]["valid"] for r in data[s]) / len(data[s]),
            "mean_requirement_mutant_score": sum(data[s][r][arm]["score"] for r in data[s]) / len(data[s]),
            "named_mutants_killed": summary["arms"][arm][s]["killed_mutants"],
            "all_mutants": summary["services"][s]["mutants"]} for s in SERVICES}
        arm_summary[arm]["equal_service_valid_rate"] = sum(arm_summary[arm][s]["valid_rate"] for s in SERVICES) / 4
        arm_summary[arm]["equal_service_requirement_mutant_score"] = sum(
            arm_summary[arm][s]["mean_requirement_mutant_score"] for s in SERVICES) / 4
    comparisons = {
        "traceable_minus_same_model_reqonly": bootstrap(data, "reqtest_traceable", "raitg_gptoss_reqonly"),
        "traceable_minus_same_model_full": bootstrap(data, "reqtest_traceable", "raitg_gptoss_full"),
        "traceable_minus_published_full": bootstrap(data, "reqtest_traceable", "raitg_published_full"),
        "traceable_minus_published_reqonly": bootstrap(data, "reqtest_traceable", "raitg_published_reqonly"),
    }
    cost = json.loads((RESULT / "generation-cost.json").read_text(encoding="utf-8"))
    report = {"design": "Post-hoc four-service matched GPT-OSS 120B comparison; equal weight per service; requirements resampled within service.",
              "protocol": "evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md",
              "model": "openai/gpt-oss-120b", "provider": "Groq", "temperature": 0,
              "bootstrap": {"replicates": BOOTSTRAPS, "seed": SEED, "unit": "requirement within service",
                            "ci": "percentile 95%"},
              "service_sample_sizes": {s: len(data[s]) for s in SERVICES},
              "arm_summaries": arm_summary, "comparisons": comparisons,
              "inference_cost": cost,
              "limits": ["All requirements and apps come from the public RAITG v5 corpus; this is not an external holdout.",
                         "The study is post hoc and uses one generation per requirement; no between-seed variability is estimated.",
                         "Four apps from one benchmark do not establish between-project generalization.",
                         "Published Claude artifacts are cross-model context; the matched comparisons are 120B vs 120B.",
                         "The result cannot prove global originality or superiority over every prior method."]}
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
