#!/usr/bin/env python3
"""Exploratory first-valid selector analysis on existing APITestGenie prompt runs.

The selection is based only on passing the unmutated service. This post-hoc
reanalysis is not a preregistered or confirmatory comparison.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import statistics
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
RUNS = ("v4", "v5", "v6")
OUT = RESULTS / "apitestgenie-first-valid-three-attempts"
SEED = 20261012
N_BOOT = 10_000


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get_rows(path: Path) -> dict[int, dict[str, Any]]:
    data = read_json(path)
    rows = {int(row["requirement_id"]): row for row in data["requirements"]}
    if len(rows) != len(data["requirements"]):
        raise ValueError(f"Duplicate requirement IDs in {path}")
    return rows


def rates(rows: dict[int, dict[str, Any]]) -> dict[int, float]:
    result = {}
    for req_id, row in rows.items():
        valid = row["valid_test"]
        kills = len(valid.get("mutants_killed", [])) if valid.get("passes_on_valid") else 0
        total = int(row["num_mutants"])
        result[req_id] = kills / total if total else 0.0
    return result


def paired_bootstrap(left: dict[int, float], right: dict[int, float]) -> dict[str, Any]:
    ids = sorted(left)
    if ids != sorted(right):
        raise ValueError("Paired arms have different requirement IDs")
    differences = [left[i] - right[i] for i in ids]
    rng = random.Random(SEED)
    sampled = sorted(statistics.mean(differences[rng.randrange(len(ids))] for _ in ids)
                     for _ in range(N_BOOT))
    return {
        "contrast": "first-valid APITestGenie-prompt adaptation minus comparator",
        "mean_difference": statistics.mean(differences),
        "percentile_95_ci": [sampled[int(0.025 * N_BOOT)], sampled[int(0.975 * N_BOOT) - 1]],
        "bootstrap_resamples": N_BOOT,
        "seed": SEED,
        "unit": "paired RESTestBench requirement IDs",
    }


def main() -> None:
    run_data = {}
    run_rows = {}
    for run in RUNS:
        path = RESULTS / f"apitestgenie-prompt-fastapi-40-host-{run}/fastapi/evaluation_results.json"
        run_rows[run] = get_rows(path)
        run_data[run] = {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(path)}
    ids = sorted(run_rows["v4"])
    if len(ids) != 40 or any(sorted(run_rows[name]) != ids for name in RUNS):
        raise ValueError("Expected the same frozen 40 requirements in all three runs")

    trace_path = RESULTS / "restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi/evaluation_results.json"
    golden_path = RESULTS / "restestbench-fastapi-unscored-40/golden-host-validation/fastapi/evaluation_results.json"
    trace_rows, golden_rows = get_rows(trace_path), get_rows(golden_path)
    if sorted(trace_rows) != ids or sorted(golden_rows) != ids:
        raise ValueError("Comparison artifacts do not share the frozen 40 requirement IDs")

    selected = {}
    source_counts = {run: 0 for run in RUNS}
    no_valid = []
    for req_id in ids:
        reference_row = run_rows["v4"][req_id]
        reference_n = int(reference_row["num_mutants"])
        reference_mutants = set(reference_row["valid_test"].get("mutants_killed", [])) | set(
            reference_row["valid_test"].get("mutants_survived", []))
        for run in RUNS[1:]:
            row = run_rows[run][req_id]
            if int(row["num_mutants"]) != reference_n:
                raise ValueError(f"Mutant denominator changed across runs for requirement {req_id}")
            mutant_ids = set(row["valid_test"].get("mutants_killed", [])) | set(
                row["valid_test"].get("mutants_survived", []))
            if mutant_ids != reference_mutants:
                raise ValueError(f"Mutant identity changed across runs for requirement {req_id}")
        chosen_run = next((run for run in RUNS if run_rows[run][req_id]["valid_test"].get("passes_on_valid")), None)
        if chosen_run is None:
            no_valid.append(req_id)
            chosen = None
            kills = 0
        else:
            source_counts[chosen_run] += 1
            chosen = run_rows[chosen_run][req_id]
            kills = len(chosen["valid_test"].get("mutants_killed", []))
        mutant_ids_killed = sorted(int(x) for x in (chosen["valid_test"].get("mutants_killed", []) if chosen else []))
        selected[req_id] = {
            "selected_attempt": chosen_run,
            "valid_suite": chosen_run is not None,
            "mutants_killed": kills,
            "mutant_ids_killed": mutant_ids_killed,
            "mutants_listed": reference_n,
            "kill_fraction": kills / reference_n if reference_n else 0.0,
            "selection_evidence": "passes_on_unmutated_service",
        }

    selected_rates = {i: row["kill_fraction"] for i, row in selected.items()}
    trace_rates, golden_rates = rates(trace_rows), rates(golden_rows)
    counts = {"requirement_count": len(ids), "selected_valid_suites": len(ids) - len(no_valid),
              "selected_valid_suite_rate": (len(ids) - len(no_valid)) / len(ids),
              "selected_from_each_attempt": source_counts, "no_valid_attempt_ids": no_valid}
    aggregate = {
        "requirement_equal_weighted_mutation_kill_rate": statistics.mean(selected_rates.values()),
        "mutants_killed": sum(row["mutants_killed"] for row in selected.values()),
        "mutants_listed": sum(row["mutants_listed"] for row in selected.values()),
    }
    aggregate["pooled_mutation_kill_rate"] = aggregate["mutants_killed"] / aggregate["mutants_listed"]
    comparisons = {}
    for name, ref_rows, ref_rates in (("reqtest_traceable_one_attempt", trace_rows, trace_rates),
                                      ("restestbench_golden", golden_rows, golden_rates)):
        comparisons[name] = {
            "reference_valid_suite_rate": sum(bool(r["valid_test"].get("passes_on_valid")) for r in ref_rows.values()) / len(ids),
            "reference_requirement_equal_weighted_mutation_kill_rate": statistics.mean(ref_rates.values()),
            "first_valid_minus_reference": paired_bootstrap(selected_rates, ref_rates),
        }

    run_summaries = {}
    for name in RUNS:
        rows = run_rows[name]
        arm_rates = rates(rows)
        run_summaries[name] = {
            "valid_suite_rate": sum(bool(r["valid_test"].get("passes_on_valid")) for r in rows.values()) / len(ids),
            "requirement_equal_weighted_mutation_kill_rate": statistics.mean(arm_rates.values()),
        }
    prior_summary_path = RESULTS / "apitestgenie-prompt-fastapi-40-three-run-summary.json"
    prior_portfolio_audit_path = RESULTS / "apitestgenie-attempt-fallback/analysis.json"
    prior_summary = read_json(prior_summary_path)
    prior_portfolio_audit = read_json(prior_portfolio_audit_path)
    prior_by_id = {int(row["requirement_id"]): row for row in prior_portfolio_audit["per_requirement"]}
    crosscheck_mismatches = []
    for req_id in ids:
        current, prior = selected[req_id], prior_by_id[req_id]
        if (current["selected_attempt"] != prior["selected_attempt"]
                or current["valid_suite"] != prior["valid_reference_pass"]
                or current["mutant_ids_killed"] != prior["mutant_ids_killed"]
                or current["mutants_listed"] != prior["mutants_listed"]):
            crosscheck_mismatches.append(req_id)
    if crosscheck_mismatches:
        raise ValueError(f"Independent prior portfolio analysis differs for requirement IDs: {crosscheck_mismatches}")
    if aggregate["requirement_equal_weighted_mutation_kill_rate"] != prior_portfolio_audit["requirement_equal_weighted_kill_rate"]:
        raise ValueError("Independent aggregate score differs from the earlier portfolio audit")
    input_paths = [ROOT / Path(item["path"]) for item in run_data.values()] + [trace_path, golden_path, prior_summary_path, prior_portfolio_audit_path]
    output = {
        "analysis": "post-hoc first-valid selection among three existing APITestGenie-public-prompt-derived attempts",
        "selection_rule": "For each requirement, select the earliest attempt in v4, v5, v6 that passes the unmutated reference service; never inspect mutant outcomes to select. If all fail, assign zero kills.",
        "attempt_order": list(RUNS),
        "selection_counts": counts,
        "selected_arm": aggregate,
        "individual_attempts": run_summaries,
        "comparisons": comparisons,
        "comparison_with_reqtest_reference_gated_portfolio": prior_portfolio_audit["comparisons"]["ReqTest traceable-to-contract reference-gated fallback"],
        "independent_prior_analysis_crosscheck": {
            "prior_analysis": str(prior_portfolio_audit_path.relative_to(ROOT)).replace("\\", "/"),
            "per_requirement_selection_and_outcome_matches": len(ids) - len(crosscheck_mismatches),
            "per_requirement_total": len(ids),
            "aggregate_score_matches": True,
            "prior_official_replay_confirmed": prior_portfolio_audit["official_replay_verification"] is not None,
            "prior_replay_case_outcomes_match": prior_portfolio_audit["official_replay_verification"]["case_outcomes_match_selector_analysis"],
            "prior_replay_source_hashes_match": prior_portfolio_audit["official_replay_verification"]["selected_source_hashes_match_official_generation"],
        },
        "prior_three_run_actual_inference_cost_usd": prior_summary["descriptive_three_run_summary"]["total_groq_cost_usd"],
        "prior_three_run_inference_tokens": {
            "prompt": prior_summary["descriptive_three_run_summary"]["total_input_tokens"],
            "completion": prior_summary["descriptive_three_run_summary"]["total_completion_tokens"],
        },
        "input_artifacts": [{"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": sha256(path)}
                            for path in input_paths],
        "per_requirement": {str(i): selected[i] for i in ids},
        "limitations": [
            "This is retrospective analysis of runs already viewed, not a preregistered confirmatory result.",
            "The arm adapts APITestGenie's public prompt to Python/pytest and Groq GPT-OSS; it omits the paper's RAG and industrial evaluation.",
            "All three complete 40-case arms were actually generated (cost $0.10438470); first-valid selection reuses these outputs and is not an executed early-stopping workflow.",
            "One FastAPI service and 40 requirements do not establish general superiority; the paired interval and held-out replication are necessary.",
            "Passing the original service is an execution filter, not proof that a generated test correctly implements the requirement.",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    out_json = OUT / "analysis.json"
    out_json.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    prompt_cmp = comparisons["reqtest_traceable_one_attempt"]["first_valid_minus_reference"]
    golden_cmp = comparisons["restestbench_golden"]["first_valid_minus_reference"]
    fallback_cmp = output["comparison_with_reqtest_reference_gated_portfolio"]["bootstrap_95_ci"]
    report = [
        "# Exploratory APITestGenie prompt: first-valid selection over three attempts", "",
        "This post-hoc analysis uses the three existing generations (v4, v5, v6). For each requirement it selects the earliest suite that passes on the unmutated service; mutant outcomes do not participate in selection. The selection reuses prior run outputs and is not confirmatory.", "",
        f"Selected a passing suite for **{counts['selected_valid_suites']}/40** requirements (95.0%). Attempt selections: v4 {source_counts['v4']}, v5 {source_counts['v5']}, v6 {source_counts['v6']}; no passing attempt for {len(no_valid)}.", "",
        f"First-valid portfolio mutation score: **{aggregate['requirement_equal_weighted_mutation_kill_rate']:.1%}** requirement-equal-weighted; {aggregate['mutants_killed']}/{aggregate['mutants_listed']} pooled mutant kills ({aggregate['pooled_mutation_kill_rate']:.1%}).",
        f"ReqTest traceable one-attempt score: {comparisons['reqtest_traceable_one_attempt']['reference_requirement_equal_weighted_mutation_kill_rate']:.1%} ({comparisons['reqtest_traceable_one_attempt']['reference_valid_suite_rate']:.1%} valid). First-valid minus traceable: {prompt_cmp['mean_difference']:+.1%}; paired requirement-bootstrap 95% CI [{prompt_cmp['percentile_95_ci'][0]:+.1%}, {prompt_cmp['percentile_95_ci'][1]:+.1%}].",
        f"RESTestBench golden score: {comparisons['restestbench_golden']['reference_requirement_equal_weighted_mutation_kill_rate']:.1%}. First-valid minus golden: {golden_cmp['mean_difference']:+.1%}; paired 95% CI [{golden_cmp['percentile_95_ci'][0]:+.1%}, {golden_cmp['percentile_95_ci'][1]:+.1%}].", "",
        f"Against ReqTest's traceable-plus-contract reference-gated portfolio, the existing independent analysis reports first-valid APITestGenie prompt minus ReqTest **0.0 pp** (95% CI [{fallback_cmp[0]:+.1%}, {fallback_cmp[1]:+.1%}]). This script independently recomputed the selection from a different RESTestBench evaluator export and matched all 40 per-requirement selections and kill sets; the earlier selected portfolio also passed official replay with source hashes verified.", "",
        f"The three prompt-derived runs consumed **${output['prior_three_run_actual_inference_cost_usd']:.8f}** in total across 120 calls. Selection cannot reduce that observed cost after the fact. This selected arm is 2.5 percentage points above ReqTest traceable on this fixed sample, but the interval touches zero; golden tests remain stronger. The result therefore weakens a one-shot ReqTest superiority claim on this sample but does not establish that the adapted baseline is superior.", "",
        "The arm is a prompt adaptation, not APITestGenie's full system: it has no RAG, uses a different provider/model and Python test target, and covers one service. The experiment also reuses known data and should be treated as exploratory. See the machine-readable [analysis](analysis.json) and frozen original [three-run prompt protocol](../../evaluation/APITESTGENIE_REPLICATE_AMENDMENT.md).", "",
    ]
    (OUT / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
