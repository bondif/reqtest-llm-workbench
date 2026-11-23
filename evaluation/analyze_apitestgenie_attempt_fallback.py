#!/usr/bin/env python3
"""Retrospective reference-only first-valid selection over APITestGenie prompt repeats."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = [
    ROOT / f"results/apitestgenie-prompt-fastapi-40-host-{v}/fastapi/execution_results.json"
    for v in ("v4", "v5", "v6")
]
MANIFESTS = [p.with_name("generation_manifest.json") for p in RUNS]
SOURCE_SUMMARY = ROOT / "results/restestbench-fastapi-unscored-40-summary.json"
FALLBACK_SUMMARY = ROOT / "results/validation-gated-fallback-cross-service.json"
SAMPLE = ROOT / "results/restestbench-fastapi-unscored-sample-40.json"
OUT = ROOT / "results/apitestgenie-attempt-fallback"
N_BOOTSTRAP = 20_000
SEED = 20261012


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_run(path: Path) -> dict[int, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    out: dict[int, dict] = {}
    for req_id in {int(r["requirement_id"]) for r in data["results"]}:
        rows = [r for r in data["results"] if int(r["requirement_id"]) == req_id]
        valid = [r for r in rows if r.get("execution_context") == "valid"]
        if len(valid) != 1:
            raise ValueError(f"{path}: requirement {req_id} has {len(valid)} valid-reference rows")
        mutants = {}
        for row in rows:
            context = row.get("execution_context", "")
            if context.startswith("mutated_"):
                idx = int(context.removeprefix("mutated_"))
                if idx in mutants:
                    raise ValueError(f"{path}: duplicate requirement/mutant {req_id}/{idx}")
                mutants[idx] = bool(row["passed"])
        out[req_id] = {"valid_pass": bool(valid[0]["passed"]), "mutant_pass": mutants}
    return out


def paired_bootstrap(a: dict[int, float], b: dict[int, float], seed: int) -> list[float]:
    ids = sorted(set(a) & set(b))
    if len(ids) != len(a) or len(ids) != len(b):
        raise ValueError("paired arms have different requirement IDs")
    deltas = [a[i] - b[i] for i in ids]
    rng = random.Random(seed)
    vals = sorted(statistics.mean(rng.choice(deltas) for _ in ids) for _ in range(N_BOOTSTRAP))
    return [vals[int(.025 * N_BOOTSTRAP)], vals[int(.975 * N_BOOTSTRAP) - 1]]


def main() -> None:
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    expected = {int(r["id"]): int(r["mutant_count"]) for r in sample["requirements"]}
    runs = [load_run(p) for p in RUNS]
    if any(set(run) != set(expected) for run in runs):
        raise ValueError("one or more APITestGenie prompt runs do not match the frozen requirement set")
    per_attempt_cost: list[dict[int, float]] = []
    for manifest_path in MANIFESTS:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        costs = {int(row["requirement_id"]): float(row.get("generation_cost", 0.0)) for row in manifest["tests"]}
        if set(costs) != set(expected):
            raise ValueError(f"{manifest_path}: manifest does not match all expected requirement IDs")
        per_attempt_cost.append(costs)

    # Selection reads only the unmutated-reference pass bit, in fixed v4 -> v5 -> v6 order.
    selected: dict[int, dict] = {}
    per_req = []
    for req_id in sorted(expected):
        chosen = next((idx for idx, run in enumerate(runs) if run[req_id]["valid_pass"]), None)
        if chosen is None:
            killed = set()
            attempted = set()
        else:
            attempted = set(runs[chosen][req_id]["mutant_pass"])
            killed = {i for i, passed in runs[chosen][req_id]["mutant_pass"].items() if not passed}
        # Use the listed-mutant count, not the successfully run subset, as denominator.
        frac = len(killed) / expected[req_id]
        selected[req_id] = {"valid": chosen is not None, "kill_fraction": frac}
        per_req.append({
            "requirement_id": req_id,
            "selected_attempt": None if chosen is None else f"v{chosen + 4}",
            "valid_reference_pass": chosen is not None,
            "mutants_listed": expected[req_id],
            "mutants_attempted": len(attempted),
            "mutants_killed": len(killed),
            "mutant_ids_killed": sorted(killed),
            "mutants_not_attempted": expected[req_id] - len(attempted),
            "kill_fraction_over_listed": frac,
        })
    kills = sum(r["mutants_killed"] for r in per_req)
    listed = sum(expected.values())

    selected_dir = OUT / "selected-first-valid"
    selected_manifest = selected_dir / "selection.json"
    selected_run = json.loads(selected_manifest.read_text(encoding="utf-8")) if selected_manifest.is_file() else None
    if selected_run is not None:
        if selected_run.get("selection_uses_mutant_results") is not False:
            raise ValueError("ReqTest portfolio selection does not declare reference-only selection")
        command_rows = {int(row["requirement_id"]): row for row in selected_run["tests"]}
        if set(command_rows) != set(expected):
            raise ValueError("ReqTest portfolio output has mismatched requirement IDs")
        for row in per_req:
            req_id = int(row["requirement_id"])
            chosen_idx = next((i for i, run in enumerate(runs) if run[req_id]["valid_pass"]), None)
            expected_label = f"candidate_{chosen_idx + 1}" if chosen_idx is not None else "neither_valid"
            out_row = command_rows[req_id]
            if out_row["selection"] != expected_label:
                raise ValueError(f"ReqTest CLI selection differs from reference-only analysis for requirement {req_id}")
            if chosen_idx is not None:
                selected_path = selected_dir / out_row["test_file"]
                if sha(selected_path) != out_row["source_sha256"]:
                    raise ValueError(f"ReqTest selected source hash mismatch for requirement {req_id}")
        output_counts = selected_run["selection_counts"]
        expected_counts = {f"candidate_{i+1}": sum(r["selected_attempt"] == f"v{i+4}" for r in per_req) for i in range(3)}
        expected_counts["neither_valid"] = sum(r["selected_attempt"] is None for r in per_req)
        if output_counts != expected_counts:
            raise ValueError("ReqTest CLI selection counts do not match analysis")
    replay_dir = OUT / "official-replay" / "fastapi"
    replay_path = replay_dir / "evaluation_results.json"
    replay_summary = None
    if replay_path.is_file():
        replay = json.loads(replay_path.read_text(encoding="utf-8"))
        replay_rows = {int(row["requirement_id"]): row for row in replay["requirements"]}
        if set(replay_rows) != set(expected):
            raise ValueError("Official replay has mismatched requirement IDs")
        replay_manifest = json.loads((replay_dir / "generation_manifest.json").read_text(encoding="utf-8"))
        manifest_rows = {int(row["requirement_id"]): row for row in replay_manifest["tests"]}
        if set(manifest_rows) != set(expected):
            raise ValueError("Official replay generation manifest has mismatched requirement IDs")
        for row in per_req:
            req_id = int(row["requirement_id"])
            evaluated = replay_rows[req_id]
            valid_outcome = bool(evaluated["valid_test"]["passes_on_valid"])
            kills_outcome = sorted(int(i) for i in evaluated["valid_test"]["mutants_killed"])
            if valid_outcome != row["valid_reference_pass"]:
                raise ValueError(f"Official replay reference outcome mismatch for requirement {req_id}")
            if kills_outcome != row["mutant_ids_killed"]:
                raise ValueError(f"Official replay mutant kill set mismatch for requirement {req_id}")
            if row["valid_reference_pass"]:
                copied = selected_dir / command_rows[req_id]["test_file"]
                executed = replay_dir / manifest_rows[req_id]["test_file"]
                if sha(copied) != sha(executed):
                    raise ValueError(f"Official replay source differs from selected source for requirement {req_id}")
        result_replay = replay["summary"]
        if int(result_replay["valid_score"]) != kills or int(result_replay["valid_max_score"]) != listed:
            raise ValueError("Official replay aggregate mutant outcome differs from selection analysis")
        replay_execution = json.loads((replay_dir / "execution_results.json").read_text(encoding="utf-8"))
        replay_summary = {
            "evaluation_summary": result_replay,
            "total_executions": int(replay_execution["total_executions"]),
            "skipped_mutations": int(replay_execution["skipped_mutations"]),
            "case_outcomes_match_selector_analysis": True,
            "selected_source_hashes_match_official_generation": True,
        }

    primary = {i: d["kill_fraction"] for i, d in selected.items()}
    valid_count = sum(d["valid"] for d in selected.values())
    sequential_calls = 0
    sequential_cost = 0.0
    for req_id in expected:
        for attempt_idx, run in enumerate(runs):
            sequential_calls += 1
            sequential_cost += per_attempt_cost[attempt_idx][req_id]
            if run[req_id]["valid_pass"]:
                break
    base = json.loads(SOURCE_SUMMARY.read_text(encoding="utf-8"))
    trace = {int(r["requirement_id"]): r["traceable"]["kill_rate_over_listed"] for r in base["per_requirement"]}
    fallback = json.loads(FALLBACK_SUMMARY.read_text(encoding="utf-8"))["datasets"][0]["per_requirement"]
    gated = {int(r["requirement_id"]): r["kill_fraction"] for r in fallback}
    if set(trace) != set(primary) or set(gated) != set(primary):
        raise ValueError("ReqTest reference arms differ from APITestGenie requirements")

    scores = {
        "APITestGenie-prompt first-valid-of-three": primary,
        "ReqTest traceable single arm": trace,
        "ReqTest traceable-to-contract reference-gated fallback": gated,
    }
    comparisons = {}
    for label, comparator in list(scores.items())[1:]:
        ci = paired_bootstrap(primary, comparator, SEED)
        comparisons[label] = {
            "difference_apitestgenie_first_valid_minus_comparator": statistics.mean(primary[i] - comparator[i] for i in primary),
            "bootstrap_95_ci": ci,
        }
    result = {
        "analysis": "retrospective, exploratory first-reference-valid selection across three APITestGenie-prompt generations",
        "selection_rule": "choose the first passing unmutated-reference attempt in fixed v4, v5, v6 order; if all fail, score zero; mutant results are never used for selection",
        "attempts": [f"v{i}" for i in (4, 5, 6)],
        "attempt_execution_sha256": {f"v{i+4}": sha(path) for i, path in enumerate(RUNS)},
        "sample_manifest_sha256": sha(SAMPLE),
        "reqtest_summary_sha256": sha(SOURCE_SUMMARY),
        "fallback_summary_sha256": sha(FALLBACK_SUMMARY),
        "reqtest_portfolio_selection_sha256": sha(selected_manifest) if selected_run is not None else None,
        "official_replay_evaluation_sha256": sha(replay_path) if replay_path.is_file() else None,
        "official_replay_verification": replay_summary,
        "bootstrap": {"resamples": N_BOOTSTRAP, "seed": SEED, "unit": "paired requirements", "interval": "percentile"},
        "requirements": len(expected),
        "mutants_listed": listed,
        "attempts_selected": {f"v{i+4}": sum(r["selected_attempt"] == f"v{i+4}" for r in per_req) for i in range(3)},
        "no_valid_attempt": sum(not r["valid_reference_pass"] for r in per_req),
        "valid_rate": valid_count / len(expected),
        "requirement_equal_weighted_kill_rate": statistics.mean(primary.values()),
        "pooled_mutants_killed": kills,
        "pooled_kill_rate_over_listed": kills / listed,
        "three_full_sweep_cost_usd": sum(sum(costs.values()) for costs in per_attempt_cost),
        "reference_gated_retry_policy": {
            "rule": "request v4 for each requirement; retry failures with v5; retry remaining failures with v6; stop at first reference pass",
            "calls": sequential_calls,
            "cost_usd_from_saved_per_request_manifests": sequential_cost,
            "cost_note": "Post-hoc policy replay estimate from saved per-request charges and reference pass outcomes; no calls were made by this analysis.",
        },
        "comparisons": comparisons,
        "per_requirement": per_req,
        "limitations": [
            "The three candidate sets and their results were already known; this is retrospective, not confirmatory.",
            "The arm is an APITestGenie-prompt adaptation, not the full paper system, which includes RAG and different models/data.",
            "The APITestGenie arm has three inference attempts per requirement; ReqTest comparators have one and two respectively. Scores are not cost-normalized.",
            "Reference-only candidate selection is a validation-gated portfolio policy. It does not establish a new generation method or field-wide originality.",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("valid_rate", "requirement_equal_weighted_kill_rate", "pooled_mutants_killed", "mutants_listed", "attempts_selected", "no_valid_attempt", "three_full_sweep_cost_usd", "reference_gated_retry_policy", "comparisons")}, indent=2))


if __name__ == "__main__":
    main()
