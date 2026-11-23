"""Stratified requirement bootstrap across the two matched RAITG applications."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = ROOT / "results/raitg-task-manager-comparison"
FR = ROOT / "results/fastapi-restful-confirmation"
OUT = ROOT / "results/raitg-cross-service-comparison"
N_BOOT = 10000
SEED = 20261010
SERVICES = ("fastapi-task-manager", "fastapi-restful")
ARMS = ("reqtest_traceable", "reqtest_contract", "raitg_gptoss_reqonly", "raitg_gptoss_full",
        "raitg_published_reqonly", "raitg_published_full")

TASK_MANAGER_MAP = {
    "reqtest_traceable": "reqtest_traceable", "reqtest_contract": "reqtest_contract",
    "raitg_reqonly": "raitg_gptoss_reqonly", "raitg_full": "raitg_gptoss_full",
    "raitg_published_reqonly": "raitg_published_reqonly", "raitg_published_full": "raitg_published_full",
}


def load_records() -> dict[str, dict[str, dict]]:
    data: dict[str, dict[str, dict]] = {service: {} for service in SERVICES}
    with (TM / "per-requirement-metrics.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            arm = TASK_MANAGER_MAP[row["arm"]]
            req = row["requirement_id"]
            data["fastapi-task-manager"].setdefault(req, {})[arm] = {
                "valid": int(row["valid_on_original"]),
                "score": float(row["mutant_kill_rate"]),
                "killed": int(row["mutants_killed"]),
            }
    with (FR / "per-requirement-metrics.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            req = row["requirement_id"]
            for arm in ARMS:
                prefix = arm
                data["fastapi-restful"].setdefault(req, {})[arm] = {
                    "valid": int(row[f"{prefix}_valid_on_original"] == "True"),
                    "score": float(row[f"{prefix}_requirement_mutant_score"]),
                    "killed": int(row[f"{prefix}_killed_mutants"]),
                }
    for service in SERVICES:
        for req, values in data[service].items():
            missing = set(ARMS) - set(values)
            if missing:
                raise RuntimeError(f"{service}/{req} missing arms: {sorted(missing)}")
    return data


def boot_diff(data, candidate: str, baseline: str) -> dict:
    differences = {service: [data[service][req][candidate]["score"] - data[service][req][baseline]["score"]
                             for req in data[service]] for service in SERVICES}
    valid_differences = {service: [data[service][req][candidate]["valid"] - data[service][req][baseline]["valid"]
                                   for req in data[service]] for service in SERVICES}
    rng = random.Random(SEED)
    samples, valid_samples = [], []
    for _ in range(N_BOOT):
        service_means, service_valid_means = [], []
        for service in SERVICES:
            n = len(differences[service])
            indices = [rng.randrange(n) for _ in range(n)]
            service_means.append(sum(differences[service][i] for i in indices) / n)
            service_valid_means.append(sum(valid_differences[service][i] for i in indices) / n)
        samples.append(sum(service_means) / len(service_means))
        valid_samples.append(sum(service_valid_means) / len(service_valid_means))
    sorted_scores = sorted(samples)
    sorted_valid = sorted(valid_samples)
    flat = [v for service in SERVICES for v in differences[service]]
    return {
        "candidate": candidate, "baseline": baseline,
        "stratified_mean_requirement_mutant_score_difference": sum(
            sum(differences[s]) / len(differences[s]) for s in SERVICES) / len(SERVICES),
        "percentile_95_ci": [sorted_scores[int(0.025 * N_BOOT)], sorted_scores[int(0.975 * N_BOOT)]],
        "stratified_validity_rate_difference": sum(
            sum(valid_differences[s]) / len(valid_differences[s]) for s in SERVICES) / len(SERVICES),
        "validity_percentile_95_ci": [sorted_valid[int(0.025 * N_BOOT)], sorted_valid[int(0.975 * N_BOOT)]],
        "requirement_wins_ties_losses": [sum(x > 0 for x in flat), sum(x == 0 for x in flat), sum(x < 0 for x in flat)],
        "per_service": {
            service: {
                "mean_requirement_mutant_score_difference": sum(differences[service]) / len(differences[service]),
                "validity_rate_difference": sum(valid_differences[service]) / len(valid_differences[service]),
            } for service in SERVICES
        },
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = load_records()
    with (OUT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ("service", "requirement_id", "arm", "valid_on_original", "mutants_killed", "requirement_mutant_score")
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for service in SERVICES:
            for req, arms in data[service].items():
                for arm, result in arms.items():
                    writer.writerow({"service": service, "requirement_id": req, "arm": arm,
                                     "valid_on_original": result["valid"], "mutants_killed": result["killed"],
                                     "requirement_mutant_score": result["score"]})
    summaries = {}
    for arm in ARMS:
        summaries[arm] = {service: {
            "requirements": len(data[service]),
            "valid": sum(data[service][req][arm]["valid"] for req in data[service]),
            "valid_rate": sum(data[service][req][arm]["valid"] for req in data[service]) / len(data[service]),
            "mean_requirement_mutant_score": sum(data[service][req][arm]["score"] for req in data[service]) / len(data[service]),
        } for service in SERVICES}
        summaries[arm]["stratified_mean_valid_rate"] = sum(summaries[arm][s]["valid_rate"] for s in SERVICES) / len(SERVICES)
        summaries[arm]["stratified_mean_requirement_mutant_score"] = sum(
            summaries[arm][s]["mean_requirement_mutant_score"] for s in SERVICES) / len(SERVICES)

    comparisons = {
        "reqtest_traceable_minus_raitg_gptoss_reqonly": boot_diff(data, "reqtest_traceable", "raitg_gptoss_reqonly"),
        "reqtest_contract_minus_raitg_gptoss_full": boot_diff(data, "reqtest_contract", "raitg_gptoss_full"),
        "reqtest_contract_minus_raitg_published_full": boot_diff(data, "reqtest_contract", "raitg_published_full"),
        "reqtest_contract_minus_reqtest_traceable": boot_diff(data, "reqtest_contract", "reqtest_traceable"),
    }
    report = {
        "design": "Post-hoc exploratory aggregation of the 40-case Task Manager and 40-case FastAPI-restful matched RAITG v5 samples; bootstrap resamples requirements separately within each service and gives equal weight to each service.",
        "inference": {"ReqTest and RAITG GPT-OSS arms": "Groq openai/gpt-oss-20b, temperature 0; published RAITG arms use Claude Sonnet 4.6 artifacts"},
        "bootstrap": {"replicates": N_BOOT, "seed": SEED, "unit": "requirement, stratified by service", "ci": "percentile 95%"},
        "sample": {service: len(data[service]) for service in SERVICES},
        "arm_summaries": summaries,
        "comparisons": comparisons,
        "limits": [
            "Both services and requirement sets come from the public RAITG v5 corpus; this is not an independent holdout.",
            "Only two FastAPI applications are represented; stratification does not estimate between-service variance reliably.",
            "One model and one generation per requirement; no seed-to-seed variability is estimated.",
            "The same-model RAITG runs are exact pipeline replications under the frozen configuration, not the published Claude results.",
            "The results support an empirical comparison to this prior system but cannot prove global novelty or superiority over all related work.",
        ],
    }
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
