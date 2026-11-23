"""Merge four RAITG apps and bootstrap requirement-level matched differences."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = ROOT / "results/raitg-task-manager-comparison"
FR = ROOT / "results/fastapi-restful-confirmation"
NEW = ROOT / "results/raitg-remaining-apps"
OUT = ROOT / "results/raitg-four-service-comparison"
SERVICES = ("fastapi-task-manager", "fastapi-restful", "httpbin", "flaskr")
ARMS = ("reqtest_traceable", "reqtest_contract", "raitg_gptoss_reqonly", "raitg_gptoss_full",
        "raitg_published_reqonly", "raitg_published_full")
NEW_ARMS = ("reqtest_traceable", "raitg_gptoss_reqonly", "raitg_gptoss_full",
            "raitg_published_reqonly", "raitg_published_full")
SERVICE_ARMS = {"fastapi-task-manager": ARMS, "fastapi-restful": ARMS,
                "httpbin": NEW_ARMS, "flaskr": NEW_ARMS}
TASK_MAP = {"reqtest_traceable": "reqtest_traceable", "reqtest_contract": "reqtest_contract",
            "raitg_reqonly": "raitg_gptoss_reqonly", "raitg_full": "raitg_gptoss_full",
            "raitg_published_reqonly": "raitg_published_reqonly", "raitg_published_full": "raitg_published_full"}
BOOTSTRAPS = 10000
SEED = 20261010


def add(data, service, req, arm, valid, score, killed):
    data.setdefault(service, {}).setdefault(req, {})[arm] = {
        "valid": int(valid), "score": float(score), "killed": int(killed)}


def load_data():
    data = {service: {} for service in SERVICES}
    with (TM / "per-requirement-metrics.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            add(data, "fastapi-task-manager", row["requirement_id"], TASK_MAP[row["arm"]],
                row["valid_on_original"], row["mutant_kill_rate"], row["mutants_killed"])
    with (FR / "per-requirement-metrics.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            req = row["requirement_id"]
            for arm in ARMS:
                add(data, "fastapi-restful", req, arm, row[f"{arm}_valid_on_original"] == "True",
                    row[f"{arm}_requirement_mutant_score"], row[f"{arm}_killed_mutants"])

    new_summary = json.loads((NEW / "summary.json").read_text(encoding="utf-8"))
    for service in ("httpbin", "flaskr"):
        service_reqs = json.loads((ROOT / "data/cache/TestCaseGen_Research/datasets/combined.json").read_text(encoding="utf-8"))
        service_reqs = [r for r in service_reqs if r["target_app"] == service]
        service_mutants = new_summary["services"][service]["mutants"]
        valid = {arm: set(new_summary["arms"][arm][service]["valid_requirement_ids"])
                 for arm in SERVICE_ARMS[service]}
        kills = {arm: {r["id"]: 0 for r in service_reqs} for arm in SERVICE_ARMS[service]}
        for arm in SERVICE_ARMS[service]:
            with (NEW / f"mutants-{service}-{arm}.csv").open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row["killed"] != "1":
                        continue
                    failing = row["failing_tests"].casefold()
                    for req in service_reqs:
                        if f"test_{req['id'].lower()}.py" in failing:
                            kills[arm][req["id"]] += 1
        for req in service_reqs:
            for arm in SERVICE_ARMS[service]:
                k = kills[arm][req["id"]]
                add(data, service, req["id"], arm, req["id"] in valid[arm], k / service_mutants, k)

    for service in SERVICES:
        for req, arms in data[service].items():
            missing = set(SERVICE_ARMS[service]) - set(arms)
            if missing:
                raise RuntimeError(f"{service}/{req} missing arms {sorted(missing)}")
    return data


def bootstrap(data, candidate: str, baseline: str) -> dict:
    diff = {s: [data[s][r][candidate]["score"] - data[s][r][baseline]["score"] for r in data[s]]
            for s in SERVICES}
    valid_diff = {s: [data[s][r][candidate]["valid"] - data[s][r][baseline]["valid"] for r in data[s]]
                  for s in SERVICES}
    rng = random.Random(SEED)
    boot, boot_valid = [], []
    for _ in range(BOOTSTRAPS):
        svc, svc_valid = [], []
        for service in SERVICES:
            n = len(diff[service])
            idx = [rng.randrange(n) for _ in range(n)]
            svc.append(sum(diff[service][i] for i in idx) / n)
            svc_valid.append(sum(valid_diff[service][i] for i in idx) / n)
        boot.append(sum(svc) / len(svc))
        boot_valid.append(sum(svc_valid) / len(svc_valid))
    flat = [x for service in SERVICES for x in diff[service]]
    boot.sort(); boot_valid.sort()
    return {"candidate": candidate, "baseline": baseline,
            "equal_service_mean_requirement_mutant_score_difference": sum(
                sum(diff[s]) / len(diff[s]) for s in SERVICES) / len(SERVICES),
            "score_95_percentile_ci": [boot[int(0.025 * BOOTSTRAPS)], boot[int(0.975 * BOOTSTRAPS)]],
            "equal_service_validity_difference": sum(sum(valid_diff[s]) / len(valid_diff[s])
                                                       for s in SERVICES) / len(SERVICES),
            "validity_95_percentile_ci": [boot_valid[int(0.025 * BOOTSTRAPS)],
                                            boot_valid[int(0.975 * BOOTSTRAPS)]],
            "requirement_win_tie_loss": [sum(x > 0 for x in flat), sum(x == 0 for x in flat),
                                          sum(x < 0 for x in flat)],
            "per_service": {s: {"score_difference": sum(diff[s]) / len(diff[s]),
                                "validity_difference": sum(valid_diff[s]) / len(valid_diff[s])}
                            for s in SERVICES}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = load_data()
    with (OUT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        cols = ("service", "requirement_id", "arm", "valid_on_original", "mutants_killed", "requirement_mutant_score")
        wr = csv.DictWriter(fh, fieldnames=cols); wr.writeheader()
        for service in SERVICES:
            for req, arm_data in data[service].items():
                for arm, metrics in arm_data.items():
                    wr.writerow({"service": service, "requirement_id": req, "arm": arm,
                                 "valid_on_original": metrics["valid"], "mutants_killed": metrics["killed"],
                                 "requirement_mutant_score": metrics["score"]})
    summaries = {}
    for arm in ARMS:
        available = [s for s in SERVICES if arm in next(iter(data[s].values()))]
        if not available:
            continue
        summaries[arm] = {s: {"requirements": len(data[s]),
                              "valid": sum(data[s][r][arm]["valid"] for r in data[s]),
                              "valid_rate": sum(data[s][r][arm]["valid"] for r in data[s]) / len(data[s]),
                              "mean_requirement_mutant_score": sum(data[s][r][arm]["score"] for r in data[s]) / len(data[s])}
                          for s in available}
        summaries[arm]["available_services"] = available
        summaries[arm]["equal_service_valid_rate"] = sum(summaries[arm][s]["valid_rate"] for s in available) / len(available)
        summaries[arm]["equal_service_mean_requirement_mutant_score"] = sum(
            summaries[arm][s]["mean_requirement_mutant_score"] for s in available) / len(available)
    comparisons = {
        "traceable_minus_same_model_reqonly": bootstrap(data, "reqtest_traceable", "raitg_gptoss_reqonly"),
        "traceable_minus_same_model_full": bootstrap(data, "reqtest_traceable", "raitg_gptoss_full"),
        "traceable_minus_published_full": bootstrap(data, "reqtest_traceable", "raitg_published_full"),
        # Contract generation was not evaluated on httpbin/Flaskr because the latter
        # has no OpenAPI input; its prior two-service analysis remains separate.
    }
    generation_outcomes = {}
    for arm in ("reqtest_traceable", "raitg_gptoss_reqonly", "raitg_gptoss_full"):
        generation_outcomes[arm] = {}
        for service in ("httpbin", "flaskr"):
            log_dir = NEW / "generated" / arm / service
            counts = {}
            for path in log_dir.glob("*.json"):
                audit = json.loads(path.read_text(encoding="utf-8"))
                if not audit.get("requirement_id"):
                    continue
                status = audit.get("status", "unknown")
                counts[status] = counts.get(status, 0) + 1
            generation_outcomes[arm][service] = counts
    generation_cost = json.loads((NEW / "generation-cost.json").read_text(encoding="utf-8"))
    report = {"design": "Post-hoc four-service equal-weight aggregation; 10,000 bootstrap resamples stratified by service and resampling requirements within each service.",
              "service_sample_sizes": {s: len(data[s]) for s in SERVICES},
              "new_app_generation_outcomes": generation_outcomes,
              "new_app_inference_cost": generation_cost,
              "bootstrap": {"replicates": BOOTSTRAPS, "seed": SEED, "unit": "requirement within service",
                            "ci": "percentile 95%"}, "arm_summaries": summaries,
              "comparisons": comparisons,
              "limits": ["All four services and requirements come from the public RAITG v5 corpus; this is not an external holdout.",
                         "The two added services are a post-hoc extension after the Task Manager and FastAPI-restful results were known.",
                         "Equal weighting and within-service resampling do not estimate between-system variability from four systems.",
                         "One model and one generation per requirement; seed-to-seed variability is not estimated.",
                         "The analysis can assess matched performance in this benchmark but cannot prove global originality or superiority over all related work."]}
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
