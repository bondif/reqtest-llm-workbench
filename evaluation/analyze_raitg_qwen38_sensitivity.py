"""Analyze the frozen, paired Qwen RAITG sensitivity experiment."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/raitg-qwen38-sensitivity"
DATA = ROOT / "data/cache/TestCaseGen_Research/datasets/combined.json"
SERVICES = ("httpbin", "flaskr")
ARMS = ("reqtest_traceable", "raitg_gptoss_reqonly",
        "raitg_published_reqonly", "raitg_published_full")
BOOTSTRAPS, SEED = 10_000, 20261013


def load_data():
    requirements = json.loads(DATA.read_text(encoding="utf-8"))
    data = {service: {} for service in SERVICES}
    for service in SERVICES:
        reqs = [r for r in requirements if r["target_app"] == service]
        summary = json.loads((RESULT / "summary.json").read_text(encoding="utf-8"))
        n_mutants = summary["services"][service]["mutants"]
        valid = {arm: set(summary["arms"][arm][service]["valid_requirement_ids"]) for arm in ARMS}
        kills = {arm: {r["id"]: 0 for r in reqs} for arm in ARMS}
        for arm in ARMS:
            path = RESULT / f"mutants-{service}-{arm}.csv"
            with path.open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row["killed"] != "1":
                        continue
                    failing = row["failing_tests"].casefold()
                    for req in reqs:
                        if f"test_{req['id'].lower()}.py" in failing:
                            kills[arm][req["id"]] += 1
        for req in reqs:
            data[service][req["id"]] = {}
            for arm in ARMS:
                is_valid = req["id"] in valid[arm]
                adequacy = kills[arm][req["id"]] / n_mutants
                data[service][req["id"]][arm] = {
                    "valid": int(is_valid), "mutants_killed": kills[arm][req["id"]],
                    "mutation_adequacy": adequacy,
                    "effective_score": adequacy if is_valid else 0.0,
                }
    return data


def compare(data, candidate, baseline):
    score_diffs, validity_diffs = {}, {}
    for service in SERVICES:
        reqs = data[service]
        score_diffs[service] = [v[candidate]["effective_score"] - v[baseline]["effective_score"]
                                for v in reqs.values()]
        validity_diffs[service] = [v[candidate]["valid"] - v[baseline]["valid"]
                                   for v in reqs.values()]
    rng = random.Random(SEED)
    bs_score, bs_valid = [], []
    for _ in range(BOOTSTRAPS):
        ss, vv = [], []
        for s in SERVICES:
            n = len(score_diffs[s])
            ix = [rng.randrange(n) for _ in range(n)]
            ss.append(sum(score_diffs[s][i] for i in ix) / n)
            vv.append(sum(validity_diffs[s][i] for i in ix) / n)
        bs_score.append(sum(ss) / len(ss)); bs_valid.append(sum(vv) / len(vv))
    bs_score.sort(); bs_valid.sort()
    flat = [x for s in SERVICES for x in score_diffs[s]]
    return {
        "candidate": candidate, "baseline": baseline,
        "equal_service_mean_effective_score_difference": sum(sum(x) / len(x) for x in score_diffs.values()) / len(SERVICES),
        "effective_score_95_percentile_ci": [bs_score[249], bs_score[9749]],
        "equal_service_validity_difference": sum(sum(x) / len(x) for x in validity_diffs.values()) / len(SERVICES),
        "validity_95_percentile_ci": [bs_valid[249], bs_valid[9749]],
        "requirement_win_tie_loss": [sum(x > 0 for x in flat), sum(x == 0 for x in flat), sum(x < 0 for x in flat)],
        "per_service": {s: {"effective_score_difference": sum(score_diffs[s]) / len(score_diffs[s]),
                            "validity_difference": sum(validity_diffs[s]) / len(validity_diffs[s])}
                        for s in SERVICES},
    }


def main():
    data = load_data()
    per_requirement = []
    arm_summaries = {}
    for arm in ARMS:
        arm_summaries[arm] = {}
        for service in SERVICES:
            rows = list(data[service].values())
            arm_summaries[arm][service] = {
                "requirements": len(rows),
                "valid": sum(x[arm]["valid"] for x in rows),
                "validity_rate": sum(x[arm]["valid"] for x in rows) / len(rows),
                "mean_mutation_adequacy": sum(x[arm]["mutation_adequacy"] for x in rows) / len(rows),
                "mean_effective_score": sum(x[arm]["effective_score"] for x in rows) / len(rows),
                "total_mutants_killed_attributed": sum(x[arm]["mutants_killed"] for x in rows),
            }
        arm_summaries[arm]["equal_service_validity_rate"] = sum(arm_summaries[arm][s]["validity_rate"] for s in SERVICES) / len(SERVICES)
        arm_summaries[arm]["equal_service_mean_effective_score"] = sum(arm_summaries[arm][s]["mean_effective_score"] for s in SERVICES) / len(SERVICES)
    for service, reqs in data.items():
        for rid, scores in reqs.items():
            for arm, score in scores.items():
                per_requirement.append({"service": service, "requirement_id": rid, "arm": arm, **score})
    with (RESULT / "per-requirement-metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=("service", "requirement_id", "arm", "valid", "mutants_killed", "mutation_adequacy", "effective_score"))
        writer.writeheader(); writer.writerows(per_requirement)
    report = {
        "design": "Post-hoc matched sensitivity study on public RAITG v5; equal service weighting, paired requirements, within-service bootstrap.",
        "generation_model": "qwen/qwen3.8-27b",
        "scoring_correction": "evaluation/RAITG_QWEN38_BRIDGE_CORRECTION_ADDENDUM_2026-10-12.md",
        "arm_alias_note": "raitg_gptoss_reqonly is a legacy runner arm identifier; this sensitivity run used Qwen 3.8 27B for both generated arms.",
        "validity_rule": "Pytest exit 0, or exit 5 with active module-level code that executed without error, following the RAITG v5 known-good script rule.",
        "sample_sizes": {s: len(data[s]) for s in SERVICES},
        "bootstrap": {"replicates": BOOTSTRAPS, "seed": SEED, "unit": "requirement within service", "ci": "percentile 95%"},
        "arm_summaries": arm_summaries,
        "comparisons": {
            "qwen_reqtest_minus_same_model_raitg_reqonly": compare(data, "reqtest_traceable", "raitg_gptoss_reqonly"),
            "qwen_reqtest_minus_published_raitg_reqonly": compare(data, "reqtest_traceable", "raitg_published_reqonly"),
            "qwen_reqtest_minus_published_raitg_full": compare(data, "reqtest_traceable", "raitg_published_full"),
        },
        "limits": [
            "This is a post-hoc sensitivity analysis on a public benchmark already used in prior work, not an external holdout or independent replication.",
            "Only two services and one LLM generation per requirement were evaluated; seed-to-seed variability is unknown.",
            "Published RAITG arms are contextual references, not same-model controls.",
            "RAITG executable snippets were concatenated per requirement; the original RAITG scorer selected valid snippets individually. This requirement-level all-or-nothing rule can affect relative performance.",
            "The in-process requests-to-Flask bridge is an approximation of network HTTP behavior; a None-argument forwarding defect was corrected before these scores.",
            "The results do not establish global novelty or superiority over the field.",
        ],
    }
    (RESULT / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
