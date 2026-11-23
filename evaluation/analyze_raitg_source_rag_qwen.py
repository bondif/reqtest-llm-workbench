"""Paired, equal-service analysis of the exploratory source-retrieval extension."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from analyze_raitg_qwen38_sensitivity import compare

ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "results/raitg-source-rag-qwen-exploratory"
OLD = ROOT / "results/raitg-qwen38-sensitivity"
ARMS = {
    "reqtest_source_rag": NEW,
    "raitg_gptoss_full": NEW,
    "reqtest_traceable": OLD,
    "raitg_published_full": OLD,
    "raitg_published_reqonly": OLD,
}
SERVICES = ("httpbin", "flaskr")


def main() -> None:
    requirements = json.loads((ROOT / "data/cache/TestCaseGen_Research/datasets/combined.json").read_text(encoding="utf-8"))
    data = {service: {} for service in SERVICES}
    summaries = {root: json.loads((root / "summary.json").read_text(encoding="utf-8"))
                 for root in {NEW, OLD}}
    for service in SERVICES:
        reqs = [r for r in requirements if r["target_app"] == service]
        mutants = summaries[NEW]["services"][service]["mutants"]
        for req in reqs:
            data[service][req["id"]] = {}
        for arm, root in ARMS.items():
            valid = set(summaries[root]["arms"][arm][service]["valid_requirement_ids"])
            kills = {req["id"]: 0 for req in reqs}
            with (root / f"mutants-{service}-{arm}.csv").open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row["killed"] != "1":
                        continue
                    failing = row["failing_tests"].casefold()
                    for req in reqs:
                        if f"test_{req['id'].lower()}.py" in failing:
                            kills[req["id"]] += 1
            for req in reqs:
                rid = req["id"]
                data[service][rid][arm] = {
                    "valid": int(rid in valid),
                    "mutants_killed": kills[rid],
                    "effective_score": kills[rid] / mutants if rid in valid else 0.0,
                }
    arm_summary = {}
    for arm in ARMS:
        service_rows = {}
        for service in SERVICES:
            rows = [entry[arm] for entry in data[service].values()]
            service_rows[service] = {"valid": sum(x["valid"] for x in rows),
                                     "requirements": len(rows),
                                     "mean_effective_score": sum(x["effective_score"] for x in rows) / len(rows)}
        service_rows["equal_service_mean_effective_score"] = sum(
            service_rows[s]["mean_effective_score"] for s in SERVICES) / len(SERVICES)
        arm_summary[arm] = service_rows
    report = {
        "design": "Post-hoc same-benchmark source retrieval extension; Qwen generated controls, 10,000 paired within-service bootstrap samples.",
        "arms": arm_summary,
        "comparisons": {
            "source_rag_minus_traceable": compare(data, "reqtest_source_rag", "reqtest_traceable"),
            "source_rag_minus_same_model_raitg_full": compare(data, "reqtest_source_rag", "raitg_gptoss_full"),
            "source_rag_minus_published_raitg_full": compare(data, "reqtest_source_rag", "raitg_published_full"),
        },
        "limitations": ["Post-hoc method development on previously seen public tasks, not an independent holdout.",
                        "One generation per requirement, two Flask-based services, in-process HTTP bridge.",
                        "Published references used a different model and are contextual.",
                        "RAITG JSON executable snippets are concatenated per requirement; the original scorer selects valid snippets individually.",
                        "A positive benchmark result would not establish global originality or superiority."],
    }
    NEW.joinpath("analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    with NEW.joinpath("per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=("service", "requirement_id", "arm", "valid", "mutants_killed", "effective_score"))
        writer.writeheader()
        for service, reqs in data.items():
            for rid, scores in reqs.items():
                for arm, values in scores.items():
                    writer.writerow({"service": service, "requirement_id": rid, "arm": arm, **values})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
