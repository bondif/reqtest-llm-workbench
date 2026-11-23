"""Paired exploratory analysis of conservative Qwen runtime repair."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from analyze_raitg_qwen38_sensitivity import ROOT, SERVICES, compare, load_data

OUT = ROOT / "results/raitg-qwen38-repair-exploratory"
ARM = "reqtest_traceable_repair"


def main() -> None:
    data = load_data()
    summary = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    for service in SERVICES:
        valid = set(summary["arms"]["reqtest_traceable"][service]["valid_requirement_ids"])
        n_mutants = summary["services"][service]["mutants"]
        kills = {rid: 0 for rid in data[service]}
        with (OUT / f"mutants-{service}-reqtest_traceable.csv").open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["killed"] != "1":
                    continue
                failing = row["failing_tests"].casefold()
                for rid in kills:
                    if f"test_{rid.lower()}.py" in failing:
                        kills[rid] += 1
        for rid in data[service]:
            is_valid = rid in valid
            adequacy = kills[rid] / n_mutants
            data[service][rid][ARM] = {"valid": int(is_valid), "mutants_killed": kills[rid],
                                        "mutation_adequacy": adequacy,
                                        "effective_score": adequacy if is_valid else 0.0}
    arm_summary = {}
    for service in SERVICES:
        rows = [v[ARM] for v in data[service].values()]
        arm_summary[service] = {"requirements": len(rows),
                                "valid": sum(r["valid"] for r in rows),
                                "validity_rate": sum(r["valid"] for r in rows) / len(rows),
                                "mean_effective_score": sum(r["effective_score"] for r in rows) / len(rows)}
    arm_summary["equal_service_validity_rate"] = sum(arm_summary[s]["validity_rate"] for s in SERVICES) / len(SERVICES)
    arm_summary["equal_service_mean_effective_score"] = sum(arm_summary[s]["mean_effective_score"] for s in SERVICES) / len(SERVICES)
    records = []
    for service in SERVICES:
        for rid, arms in data[service].items():
            records.append({"service": service, "requirement_id": rid, **arms[ARM]})
    with (OUT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=("service", "requirement_id", "valid", "mutants_killed",
                                               "mutation_adequacy", "effective_score"))
        writer.writeheader(); writer.writerows(records)
    selections = json.loads((OUT / "candidate-validation.json").read_text(encoding="utf-8"))
    audits = [json.loads(path.read_text(encoding="utf-8")) for path in (OUT / "audits").glob("*/*.json")]
    cost = json.loads((OUT / "generation-cost.json").read_text(encoding="utf-8"))
    report = {
        "design": "Post-hoc conservative one-call runtime repair on the same 92 public RAITG v5 requirements; paired requirement bootstrap with equal service weighting.",
        "frozen_protocol": "evaluation/RAITG_QWEN38_REPAIR_EXPLORATORY_PROTOCOL_2026-10-12.md",
        "scoring_correction": "evaluation/RAITG_QWEN38_BRIDGE_CORRECTION_ADDENDUM_2026-10-12.md",
        "arm_summary": arm_summary,
        "inference_outcomes": {"complete": sum(a["status"] == "complete" for a in audits),
                               "error": sum(a["status"] == "error" for a in audits),
                               "unchanged": sum(a["status"] == "unchanged" for a in audits),
                               "statically_rejected": sum(a.get("candidate_rejected", False) for a in audits),
                               "selected_repaired": sum(x["selection"] == "repaired" for x in selections)},
        "generation_cost": cost,
        "comparisons": {
            "repair_minus_original_reqtest": compare(data, ARM, "reqtest_traceable"),
            "repair_minus_same_model_raitg_reqonly": compare(data, ARM, "raitg_gptoss_reqonly"),
            "repair_minus_published_raitg_reqonly": compare(data, ARM, "raitg_published_reqonly"),
            "repair_minus_published_raitg_full": compare(data, ARM, "raitg_published_full"),
        },
        "limits": [
            "This repair experiment was chosen after inspecting prior outcomes on the same two services; intervals are exploratory and do not support a confirmatory superiority claim.",
            "The assertion-expression safeguard is static and does not prove semantic equivalence of test setup or assertions.",
            "Two repair requests had uncertain HTTP 503 outcomes and were not retried; their original tests remained in the 92-requirement denominator. Three prior generation errors had no test source.",
            "Published RAITG arms use different models and configurations and are contextual references.",
            "RAITG executable snippets were concatenated per requirement instead of selected as individual valid units, which can change relative performance.",
            "The repair model saw diagnostics from a previous in-process bridge that forwarded None-valued request arguments incorrectly; all reported outcomes were rescored with the corrected bridge.",
        ],
    }
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
