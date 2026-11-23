"""Requirement-cluster bootstrap for the six-arm second-service comparison."""
from __future__ import annotations

import csv
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/fastapi-restful-confirmation"
ARMS = ("reqtest_traceable", "reqtest_contract", "raitg_gptoss_reqonly", "raitg_gptoss_full",
        "raitg_published_reqonly", "raitg_published_full")
SEED = 20261010
REPLICATES = 10000


def main() -> None:
    summary = json.loads((RESULT / "summary.json").read_text(encoding="utf-8"))
    reqs = json.loads((ROOT / "data/cache/TestCaseGen_Research/datasets/combined.json").read_text(encoding="utf-8"))
    reqs = [r for r in reqs if r["target_app"] == "fastapi-restful"]
    ids = [r["id"] for r in reqs]
    mutants = json.loads((ROOT / "data/cache/TestCaseGen_Research/mutants_frozen/sut2_mutants.json").read_text(encoding="utf-8"))
    per_arm: dict[str, dict[str, dict]] = {}
    for arm in ARMS:
        valid = set(summary["arms"][arm]["valid_requirement_ids"])
        matrix = {rid: {m["id"]: False for m in mutants} for rid in ids}
        unattributed_system_level_kills = []
        with (RESULT / f"mutants-{arm}.csv").open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["killed"] != "1":
                    continue
                attributed = False
                for rid in ids:
                    if f"test_{rid.lower()}.py" in row["failing_tests"].casefold():
                        matrix[rid][row["mutant_id"]] = True
                        attributed = True
                if not attributed:
                    unattributed_system_level_kills.append(row["mutant_id"])
        per_arm[arm] = {rid: {
            "valid_on_original": rid in valid,
            "killed_mutants": sum(matrix[rid].values()) if rid in valid else 0,
            "requirement_mutant_score": (sum(matrix[rid].values()) / len(mutants)) if rid in valid else 0.0,
        } for rid in ids}
        per_arm[arm]["_unattributed_system_level_kills"] = unattributed_system_level_kills

    with (RESULT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["requirement_id"] + [f"{arm}_{col}" for arm in ARMS
                                        for col in ("valid_on_original", "killed_mutants", "requirement_mutant_score")]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for rid in ids:
            row = {"requirement_id": rid}
            for arm in ARMS:
                row.update({f"{arm}_{col}": per_arm[arm][rid][col]
                            for col in ("valid_on_original", "killed_mutants", "requirement_mutant_score")})
            writer.writerow(row)

    rng = random.Random(SEED)
    comparisons = {}
    for candidate, baseline in (("reqtest_traceable", "raitg_published_full"),
                                ("reqtest_contract", "raitg_published_full"),
                                ("reqtest_traceable", "raitg_gptoss_reqonly"),
                                ("reqtest_contract", "raitg_gptoss_full"),
                                ("reqtest_contract", "reqtest_traceable")):
        differences = [per_arm[candidate][rid]["requirement_mutant_score"] -
                       per_arm[baseline][rid]["requirement_mutant_score"] for rid in ids]
        validity_diffs = [int(per_arm[candidate][rid]["valid_on_original"]) -
                          int(per_arm[baseline][rid]["valid_on_original"]) for rid in ids]
        boot = []
        boot_valid = []
        for _ in range(REPLICATES):
            sample = [rng.randrange(len(ids)) for _ in ids]
            boot.append(sum(differences[i] for i in sample) / len(sample))
            boot_valid.append(sum(validity_diffs[i] for i in sample) / len(sample))
        wins = sum(d > 0 for d in differences)
        ties = sum(d == 0 for d in differences)
        comparisons[f"{candidate}_minus_{baseline}"] = {
            "mean_requirement_mutant_score_difference": sum(differences) / len(ids),
            "percentile_95_ci": [sorted(boot)[int(0.025 * REPLICATES)], sorted(boot)[int(0.975 * REPLICATES)]],
            "validity_rate_difference": sum(validity_diffs) / len(ids),
            "validity_percentile_95_ci": [sorted(boot_valid)[int(0.025 * REPLICATES)],
                                          sorted(boot_valid)[int(0.975 * REPLICATES)]],
            "requirement_wins_ties_losses": [wins, ties, len(ids) - wins - ties],
        }
    report = {
        "bootstrap": {"unit": "requirement", "replicates": REPLICATES, "seed": SEED,
                      "interval": "percentile 95%"},
        "arms": {arm: {
            "valid_requirements": sum(per_arm[arm][rid]["valid_on_original"] for rid in ids),
            "aggregate_mutants_killed": summary["arms"][arm]["killed_mutants"],
            "aggregate_mutants_scorable": summary["arms"][arm]["scorable_mutants"],
            "mean_requirement_mutant_score": sum(per_arm[arm][rid]["requirement_mutant_score"] for rid in ids) / len(ids),
            "unattributed_system_level_kills": per_arm[arm]["_unattributed_system_level_kills"],
        } for arm in ARMS},
        "comparisons": comparisons,
        "interpretation": "Post-hoc second-service confirmation only; 40 public requirements from a corpus used by RAITG. No global originality or general superiority claim is supported by this single-sample extension.",
    }
    (RESULT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
