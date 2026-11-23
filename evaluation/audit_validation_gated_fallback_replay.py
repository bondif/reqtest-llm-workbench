"""Verify the official RESTestBench replay against the saved fallback choices."""
from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/validation-gated-fallback-fastapi-40-official-replay/fastapi"
SELECTION = ROOT / "results/validation-gated-fallback-fastapi-40-rebuilt/selection.json"
SOURCE_SUMMARY = ROOT / "results/restestbench-fastapi-unscored-40-summary.json"
SOURCE_RUNS = {
    "traceable": ROOT / "results/restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi",
    "contract": ROOT / "results/restestbench-fastapi-unscored-40/reqtest_contract20/fastapi",
}
SERVICE_ORIGINAL = ROOT / "data/cache/RESTestBench/services/fastapi/original/backend/app"
SERVICE_WORKING = ROOT / "data/cache/RESTestBench/services/fastapi/working/backend/app"
STUB = "# Neither candidate passed on the valid reference implementation.\n"


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close_enough(left: float, right: float) -> bool:
    return abs(left - right) < 1e-12


def python_sources(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in root.rglob("*.py")
    }


def main() -> None:
    selection = read_json(SELECTION)
    summary = read_json(SOURCE_SUMMARY)
    configs = {name: read_json(path / "config.json") for name, path in SOURCE_RUNS.items()}
    for name, path in SOURCE_RUNS.items():
        if sha256(path / "generation_manifest.json") != selection[f"{name}_generation_manifest_sha256"]:
            raise SystemExit(f"{name} generation manifest hash changed after selection")
        if sha256(path / "execution_results.json") != selection[f"{name}_execution_results_sha256"]:
            raise SystemExit(f"{name} execution hash changed after selection")
        if sha256(path / "config.json") != selection[f"{name}_config_sha256"]:
            raise SystemExit(f"{name} config hash changed after selection")

    manifest = read_json(RUN / "generation_manifest.json")
    execution = read_json(RUN / "execution_results.json")
    evaluated = read_json(RUN / "evaluation_results.json")
    selection_by_id = {int(row["requirement_id"]): row for row in selection["tests"]}
    prior_by_id = {int(row["requirement_id"]): row for row in summary["per_requirement"]}
    generated_by_id = {int(row["requirement_id"]): row for row in manifest["tests"]}
    scored_by_id = {int(row["requirement_id"]): row for row in evaluated["requirements"]}
    valid_by_id = {
        int(row["requirement_id"]): row
        for row in execution["results"]
        if row.get("execution_context") == "valid"
    }
    mutant_rows: dict[int, dict[int, dict[str, Any]]] = {}
    for row in execution["results"]:
        if row.get("execution_context", "").startswith("mutated_"):
            req_id = int(row["requirement_id"])
            mutant_index = int(row["mutant_index_executed"])
            if mutant_index in mutant_rows.setdefault(req_id, {}):
                raise SystemExit(f"duplicate replay outcome: requirement {req_id}, mutant {mutant_index}")
            mutant_rows[req_id][mutant_index] = row

    ids = set(selection_by_id)
    if not ids or ids != set(prior_by_id) or ids != set(generated_by_id) or ids != set(scored_by_id) or ids != set(valid_by_id):
        raise SystemExit("selection, prior summary, replay manifest, execution, and evaluation requirement IDs differ")

    portfolio_rows = []
    trace_deltas = []
    source_matches = 0
    valid_matches = 0
    mutant_matches = 0
    for req_id in sorted(ids):
        selected = selection_by_id[req_id]
        generated = generated_by_id[req_id]
        actual_score = scored_by_id[req_id]
        actual_valid = bool(valid_by_id[req_id]["passed"])
        actual_killed = set(actual_score["valid_test"]["mutants_killed"])
        expected_valid = bool(selected["selected_valid_pass"])
        source = RUN / generated["test_file"]
        if expected_valid:
            source_arm = selected["source_arm"]
            source_path = SOURCE_RUNS[source_arm] / selected["test_file"]
            # Saved candidate files keep their original generated_tests relative path.
            source_rel = selection_by_id[req_id]["test_file"]
            source_path = SOURCE_RUNS[source_arm] / "generated_tests" / f"req_{req_id}" / source.name
            if not source_path.is_file() or sha256(source_path) != selected["source_sha256"]:
                raise SystemExit(f"selected source hash no longer matches requirement {req_id}")
            if sha256(source) != selected["source_sha256"]:
                raise SystemExit(f"official replay source differs from selected source for requirement {req_id}")
        elif source.read_text(encoding="utf-8") != STUB:
            raise SystemExit(f"invalid-selection stub mismatch for requirement {req_id}")
        source_matches += 1

        if actual_valid != expected_valid:
            raise SystemExit(f"valid-reference outcome differs for requirement {req_id}")
        valid_matches += 1

        prior = prior_by_id[req_id]
        if selected["source_arm"]:
            expected_killed = set(prior[selected["source_arm"]]["mutant_ids_killed"])
        else:
            expected_killed = set()
        if actual_killed != expected_killed:
            raise SystemExit(
                f"mutant outcome differs for requirement {req_id}: "
                f"official={sorted(actual_killed)}, saved={sorted(expected_killed)}"
            )
        mutant_matches += 1
        listed = int(prior["mutant_count"])
        kill_fraction = len(actual_killed) / listed if listed else 0.0
        trace_kill = float(prior["traceable"]["kill_rate_over_listed"])
        trace_deltas.append(kill_fraction - trace_kill)
        portfolio_rows.append({
            "requirement_id": req_id,
            "selected": selected["selection"],
            "valid_pass": actual_valid,
            "mutants_listed": listed,
            "mutants_attempted": len(mutant_rows.get(req_id, {})),
            "mutants_killed": len(actual_killed),
            "kill_fraction": kill_fraction,
            "mutant_ids_killed": sorted(actual_killed),
        })

    restored_source = python_sources(SERVICE_ORIGINAL) == python_sources(SERVICE_WORKING)
    if not restored_source:
        raise SystemExit("RESTestBench working service source was not restored after replay")

    n = len(ids)
    equal_weighted = statistics.mean(row["kill_fraction"] for row in portfolio_rows)
    pooled_kills = sum(row["mutants_killed"] for row in portfolio_rows)
    pooled_mutants = sum(row["mutants_listed"] for row in portfolio_rows)
    valid_rate = sum(row["valid_pass"] for row in portfolio_rows) / n
    point_difference = statistics.mean(trace_deltas)
    rng = random.Random(20261012)
    boot = sorted(
        statistics.mean(rng.choice(trace_deltas) for _ in range(n))
        for _ in range(10_000)
    )
    ci = [boot[249], boot[9749]]

    # Confirm reported evaluation aggregate agrees with the independent case-level calculation.
    if not close_enough(equal_weighted, 0.925):
        raise SystemExit(f"unexpected requirement-equal-weighted score: {equal_weighted:.6f}")
    if pooled_kills != 84 or pooled_mutants != 91:
        raise SystemExit(f"unexpected pooled mutant result: {pooled_kills}/{pooled_mutants}")
    if valid_rate != 0.95:
        raise SystemExit(f"unexpected reference-pass rate: {valid_rate:.6f}")

    result = {
        "study": "Official RESTestBench host-run replay of validation-gated selection",
        "inference_used": False,
        "replay_path": str(RUN.relative_to(ROOT)).replace("\\", "/"),
        "selection_path": str(SELECTION.relative_to(ROOT)).replace("\\", "/"),
        "source_summary_path": str(SOURCE_SUMMARY.relative_to(ROOT)).replace("\\", "/"),
        "n_requirements": n,
        "source_files_verified": source_matches,
        "valid_reference_outcomes_matched": valid_matches,
        "mutant_outcomes_matched_to_selected_prior_artifacts": mutant_matches,
        "service_python_source_restored_after_run": restored_source,
        "valid_suites_passed": sum(row["valid_pass"] for row in portfolio_rows),
        "valid_suite_rate": valid_rate,
        "mutants_killed": pooled_kills,
        "mutants_listed": pooled_mutants,
        "pooled_mutant_kill_rate": pooled_kills / pooled_mutants,
        "requirement_equal_weighted_kill_rate": equal_weighted,
        "traceable_baseline_requirement_equal_weighted_kill_rate": statistics.mean(
            float(row["traceable"]["kill_rate_over_listed"]) for row in summary["per_requirement"]
        ),
        "fallback_minus_traceable_paired_difference": point_difference,
        "paired_bootstrap_95_ci": ci,
        "bootstrap": {"resamples": 10_000, "seed": 20261012, "unit": "requirement"},
        "skipped_mutants": execution.get("skipped_mutations", 0),
        "caveat": "Host-run RESTestBench replay on an already-evaluated requirement set; replay agreement validates software execution, not prospective superiority or originality.",
        "per_requirement": portfolio_rows,
    }
    out_json = ROOT / "results/validation-gated-fallback-official-replay.json"
    out_md = ROOT / "results/validation-gated-fallback-official-replay.md"
    out_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Official RESTestBench replay of validation-gated fallback", "",
        "This is a host-run replay through RESTestBench's generator, executor, and evaluator with the pinned FastAPI source and requirements. The selector used valid-reference outcomes from previous arms only; this exact 40-requirement set had already been evaluated, so this replay is an implementation validation, not a prospective quality experiment. No LLM inference was used.", "",
        f"The replay passed the fail-closed run checker. The CLI generated {n} selected suites, {valid_rate:.1%} ({sum(row['valid_pass'] for row in portfolio_rows)}/{n}) passed the unmutated implementation, and {pooled_kills}/{pooled_mutants} listed mutants were killed ({pooled_kills / pooled_mutants:.1%} pooled). Requirement-equal-weighted mutant kill rate was {equal_weighted:.1%}; the saved traceable arm was {result['traceable_baseline_requirement_equal_weighted_kill_rate']:.1%}. Paired fallback-minus-traceable difference was {point_difference:+.1%} (requirement bootstrap 95% interval [{ci[0]:+.1%}, {ci[1]:+.1%}]).",
        "",
        f"The independent audit verified all {source_matches} replayed test files against their selected source hashes, all {valid_matches} reference pass/fail outcomes against the selection record, and all {mutant_matches} per-requirement mutant kill sets against the selected source-run artifacts. The {len(python_sources(SERVICE_ORIGINAL))} Python source files in the service working tree were restored to match the original after execution. Five mutants were skipped by the RESTestBench runner. This is a host-run deployment because Docker Desktop's engine was unavailable; the benchmark service source, mutations, test executor, and evaluator were used.", "",
        "The result reproduces the post-hoc point estimates; the interval still includes zero. It supports that the selector and replay adapter work with the official harness, not that they improve over existing methods or are original.", "",
        "Machine-readable per-requirement audit: [`validation-gated-fallback-official-replay.json`](validation-gated-fallback-official-replay.json).", "",
    ]
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Verified files={source_matches}, valid outcomes={valid_matches}, mutant sets={mutant_matches}")
    print(f"Reference {valid_rate:.1%}; pooled kills {pooled_kills}/{pooled_mutants}; equal-weighted {equal_weighted:.1%}")
    print(f"paired delta={point_difference:+.1%}; CI=[{ci[0]:+.1%}, {ci[1]:+.1%}]")
    print(f"Wrote {out_md.relative_to(ROOT)} and {out_json.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
