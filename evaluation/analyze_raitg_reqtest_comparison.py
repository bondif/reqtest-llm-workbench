"""Paired requirement-cluster bootstrap analysis for the matched SUT4 study."""
from __future__ import annotations

import csv
import json
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = Path(os.environ.get(
    "REQTEST_RAITG_RESULT_DIR", str(ROOT / "results/raitg-task-manager-comparison")
)).resolve()
ARMS = ("raitg_reqonly", "raitg_full", "reqtest_traceable", "reqtest_contract",
        "raitg_published_reqonly", "raitg_published_full")
PRIMARY = "reqtest_traceable"
SEED = int(os.environ.get("REQTEST_RAITG_BOOTSTRAP_SEED", "20261010"))
N_BOOT = 10_000


def quantile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * p
    lo = int(position)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (position - lo)


def main() -> None:
    all_scores = json.loads((RESULT / "scores-all.json").read_text(encoding="utf-8"))
    for arm, data in all_scores.items():
        if data.get("summary", {}).get("scorer_setup_failure", False):
            raise SystemExit(
                f"Refusing analysis: {arm} has scorer setup/collection failure "
                "according to the run manifest. Re-run scoring first."
            )
    req_ids = sorted(all_scores[PRIMARY]["requirements"])
    rows = []
    rng = random.Random(SEED)
    summaries = {}
    for arm in ARMS:
        data = all_scores[arm]
        metrics = {}
        for req in req_ids:
            row = data["requirements"][req]
            metrics[req] = {
                "valid": bool(row["valid_on_original"]),
                "score": (len(set(row["killed_mutants"])) / data["summary"]["mutants"]
                          if row["valid_on_original"] else 0.0),
            }
            rows.append({"arm": arm, "requirement_id": req,
                         "valid_on_original": int(metrics[req]["valid"]),
                         "mutants_killed": len(set(row["killed_mutants"])),
                         "mutant_kill_rate": metrics[req]["score"]})
        summaries[arm] = {
            "valid_requirements": sum(x["valid"] for x in metrics.values()),
            "valid_rate": sum(x["valid"] for x in metrics.values()) / len(req_ids),
            "mean_requirement_mutant_kill_rate": sum(x["score"] for x in metrics.values()) / len(req_ids),
            "mutants_killed_by_any_valid_test": data["summary"]["killed"],
            "mutants": data["summary"]["mutants"],
            "invalid_over_60s_or_empty": data["summary"]["invalid_over_60s_or_empty"],
            "timed_out_mutant_runs": sum(bool(record.get("timed_out")) for record in data.get("mutants", [])),
        }

    comparisons = {}
    secondary_comparisons = {}
    reference = all_scores[PRIMARY]["requirements"]
    for baseline in ("raitg_reqonly", "raitg_full", "raitg_published_reqonly", "raitg_published_full"):
        other = all_scores[baseline]["requirements"]
        paired = []
        valid_diffs = []
        for req in req_ids:
            p_row, b_row = reference[req], other[req]
            p_score = len(set(p_row["killed_mutants"])) / all_scores[PRIMARY]["summary"]["mutants"] if p_row["valid_on_original"] else 0.0
            b_score = len(set(b_row["killed_mutants"])) / all_scores[baseline]["summary"]["mutants"] if b_row["valid_on_original"] else 0.0
            paired.append(p_score - b_score)
            valid_diffs.append(int(p_row["valid_on_original"]) - int(b_row["valid_on_original"]))
        boot = []
        boot_valid = []
        for _ in range(N_BOOT):
            indices = [rng.randrange(len(req_ids)) for _ in req_ids]
            boot.append(sum(paired[i] for i in indices) / len(indices))
            boot_valid.append(sum(valid_diffs[i] for i in indices) / len(indices))
        wins = sum(x > 0 for x in paired)
        losses = sum(x < 0 for x in paired)
        ties = len(paired) - wins - losses
        ci = [quantile(boot, 0.025), quantile(boot, 0.975)]
        valid_ci = [quantile(boot_valid, 0.025), quantile(boot_valid, 0.975)]
        target = comparisons if baseline in ("raitg_reqonly", "raitg_full") else secondary_comparisons
        target[f"{PRIMARY}_minus_{baseline}"] = {
            "mean_paired_requirement_mutant_kill_rate_difference": sum(paired) / len(paired),
            "paired_bootstrap_95pct_percentile_CI": ci,
            "positive_ties_negative_requirements": {"positive": wins, "tie": ties, "negative": losses},
            "valid_rate_difference": sum(valid_diffs) / len(valid_diffs),
            "valid_rate_bootstrap_95pct_percentile_CI": valid_ci,
            "preregistered_advantage_criterion_met": ci[0] > 0 and sum(valid_diffs) >= 0,
            "exploratory_only": baseline in ("raitg_published_reqonly", "raitg_published_full"),
        }

    contract_comparisons = {}
    contract_reference = all_scores["reqtest_contract"]["requirements"]
    for baseline in ("raitg_reqonly", "raitg_full", "raitg_published_reqonly", "raitg_published_full"):
        other = all_scores[baseline]["requirements"]
        paired, valid_diffs = [], []
        contract_denominator = all_scores["reqtest_contract"]["summary"]["mutants"]
        baseline_denominator = all_scores[baseline]["summary"]["mutants"]
        for req in req_ids:
            c_row, b_row = contract_reference[req], other[req]
            c_score = len(set(c_row["killed_mutants"])) / contract_denominator if c_row["valid_on_original"] else 0.0
            b_score = len(set(b_row["killed_mutants"])) / baseline_denominator if b_row["valid_on_original"] else 0.0
            paired.append(c_score - b_score)
            valid_diffs.append(int(c_row["valid_on_original"]) - int(b_row["valid_on_original"]))
        boot, boot_valid = [], []
        for _ in range(N_BOOT):
            indices = [rng.randrange(len(req_ids)) for _ in req_ids]
            boot.append(sum(paired[i] for i in indices) / len(indices))
            boot_valid.append(sum(valid_diffs[i] for i in indices) / len(valid_diffs))
        wins = sum(value > 0 for value in paired)
        losses = sum(value < 0 for value in paired)
        ci = [quantile(boot, 0.025), quantile(boot, 0.975)]
        valid_ci = [quantile(boot_valid, 0.025), quantile(boot_valid, 0.975)]
        contract_comparisons[f"reqtest_contract_minus_{baseline}"] = {
            "mean_paired_requirement_mutant_kill_rate_difference": sum(paired) / len(paired),
            "paired_bootstrap_95pct_percentile_CI": ci,
            "positive_ties_negative_requirements": {
                "positive": wins, "tie": len(paired) - wins - losses, "negative": losses
            },
            "valid_rate_difference": sum(valid_diffs) / len(valid_diffs),
            "valid_rate_bootstrap_95pct_percentile_CI": valid_ci,
            "positive_interval_and_nonlower_validity": ci[0] > 0 and sum(valid_diffs) >= 0,
            "exploratory_only": baseline in ("raitg_published_reqonly", "raitg_published_full"),
        }

    contract = all_scores["reqtest_contract"]["requirements"]
    traceable = all_scores["reqtest_traceable"]["requirements"]
    within_scores, within_valid = [], []
    for req in req_ids:
        c_row, t_row = contract[req], traceable[req]
        c_score = len(set(c_row["killed_mutants"])) / 54 if c_row["valid_on_original"] else 0.0
        t_score = len(set(t_row["killed_mutants"])) / 54 if t_row["valid_on_original"] else 0.0
        within_scores.append(c_score - t_score)
        within_valid.append(int(c_row["valid_on_original"]) - int(t_row["valid_on_original"]))
    within_boot, within_valid_boot = [], []
    for _ in range(N_BOOT):
        indices = [rng.randrange(len(req_ids)) for _ in req_ids]
        within_boot.append(sum(within_scores[i] for i in indices) / len(indices))
        within_valid_boot.append(sum(within_valid[i] for i in indices) / len(indices))
    output_within = {
        "comparison": "reqtest_contract_minus_reqtest_traceable",
        "mean_paired_requirement_mutant_kill_rate_difference": sum(within_scores) / len(within_scores),
        "paired_bootstrap_95pct_percentile_CI": [quantile(within_boot, 0.025), quantile(within_boot, 0.975)],
        "valid_rate_difference": sum(within_valid) / len(within_valid),
        "valid_rate_bootstrap_95pct_percentile_CI": [quantile(within_valid_boot, 0.025), quantile(within_valid_boot, 0.975)],
        "exploratory_only": True,
    }

    output = {"sample_n_requirements": len(req_ids), "sample_n_mutants": 54,
              "bootstrap_replicates": N_BOOT, "bootstrap_seed": SEED,
              "arm_summaries": summaries, "primary_comparisons": comparisons,
              "secondary_posthoc_comparisons": secondary_comparisons,
              "contract_strategy_comparisons": contract_comparisons,
              "within_reqtest_strategy_comparison": output_within,
              "limitations": ["Post-hoc public corpus previously used by RAITG; not an independent holdout.",
                              "Single benchmark application and single model.",
                              "Cluster bootstrap resamples requirements, not independently generated model seeds."]}
    (RESULT / "analysis.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    with (RESULT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["arm", "requirement_id", "valid_on_original",
                                                    "mutants_killed", "mutant_kill_rate"])
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
