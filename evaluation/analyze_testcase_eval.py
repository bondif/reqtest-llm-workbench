"""Compute Task 1 style fault coverage and paired problem-cluster intervals."""
from __future__ import annotations

import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "testcase-eval"
KS = (1, 5, 10, 20)


def load_scores(condition: str) -> dict[str, list[dict]]:
    path = OUT / f"{condition}-scores.jsonl"
    grouped: dict[str, list[dict]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            grouped.setdefault(row["problem_id"], []).append(row)
    for values in grouped.values():
        values.sort(key=lambda x: int(x["sample_index"]))
    return grouped


def bootstrap(differences: list[float], seed: int = 20261012, replicates: int = 10000) -> list[float]:
    rng = random.Random(seed)
    n = len(differences)
    samples = sorted(statistics.mean(differences[rng.randrange(n)] for _ in range(n))
                     for _ in range(replicates))
    return [samples[int(0.025 * replicates)], samples[int(0.975 * replicates)]]


def main() -> None:
    manifest = json.loads((OUT / "sample-manifest.json").read_text(encoding="utf-8"))
    inputs = json.loads((OUT / "local-inputs.json").read_text(encoding="utf-8"))
    denominators = {}
    for r in inputs["submissions"]:
        if r["kind"] == "wrong_submission":
            denominators[r["problem_id"]] = denominators.get(r["problem_id"], 0) + 1
    direct, traceable = load_scores("direct"), load_scores("traceable")
    expected = set(manifest["problem_ids"])
    if set(direct) != expected or set(traceable) != expected:
        raise SystemExit("Both arms must cover every frozen problem before comparison")
    summaries = {}
    per_problem = {}
    for condition, groups in (("direct", direct), ("traceable", traceable)):
        summaries[condition] = {}
        for k in KS:
            kills = set()
            for pid in expected:
                rows = groups[pid][:k]
                if len(rows) != k:
                    raise SystemExit(f"Incomplete {condition} arm at {pid}: {len(rows)}/{k}")
                for row in rows:
                    kills.update((pid, int(x["submission_id"])) for x in row["fault_results"] if x["killed"])
            denominator = sum(denominators[pid] for pid in expected)
            summaries[condition][str(k)] = {
                "faults_killed": len(kills), "fault_denominator": denominator,
                "fault_coverage": len(kills) / denominator if denominator else 0,
                "problems": len(expected),
            }
            per_problem.setdefault(str(k), {})[condition] = {
                pid: len({int(x["submission_id"]) for row in groups[pid][:k]
                          for x in row["fault_results"] if x["killed"]}) / denominators[pid]
                for pid in expected
            }
    comparisons = {}
    for k in KS:
        a, b = per_problem[str(k)]["direct"], per_problem[str(k)]["traceable"]
        diffs = [b[pid] - a[pid] for pid in manifest["problem_ids"]]
        comparisons[str(k)] = {"traceable_minus_direct_macro_difference": statistics.mean(diffs),
                               "paired_problem_bootstrap_95pct_ci": bootstrap(diffs),
                               "n_paired_problems": len(diffs)}
    generation_summaries = {}
    run_summaries = {}
    for condition, groups in (("direct", direct), ("traceable", traceable)):
        generated = [json.loads(line) for line in (OUT / f"{condition}-generations.jsonl").read_text(encoding="utf-8").splitlines()
                     if line.strip()]
        scored_rows = [row for values in groups.values() for row in values]
        fault_rows = [fault for row in scored_rows for fault in row.get("fault_results", [])]
        accepted_states = [state for row in scored_rows for state in row.get("accepted_run_statuses", [])]
        generation_summaries[condition] = {
            "n_samples": len(generated),
            "candidate_input_validity_rate": sum(bool(r.get("valid")) for r in scored_rows) / len(scored_rows),
            "unique_candidate_inputs": sum(len({r["candidate_sha256"] for r in groups[pid]}) for pid in expected),
            "inference_cost_usd": sum(float(r.get("meta", {}).get("estimated_cost_usd") or 0) for r in generated),
            "reasoning_effort": "low", "temperature": 1.0,
            "truncated_completions": sum(r.get("meta", {}).get("finish_reason") == "length" for r in generated),
            "empty_model_outputs": sum(not r.get("candidate_input", "").strip() for r in generated),
        }
        run_summaries[condition] = {
            "accepted_submission_status_counts": {status: accepted_states.count(status) for status in sorted(set(accepted_states))},
            "wrong_submission_status_counts": {status: sum(f["status"] == status for f in fault_rows)
                                                for status in sorted({f["status"] for f in fault_rows})},
            "wrong_submission_kill_outcomes": sum(f["killed"] for f in fault_rows),
            "wrong_submission_execution_records": len(fault_rows),
        }
    result = {
        "benchmark": "TestCase-Eval Task 1 (locally sandboxed subset)",
        "model": "Groq openai/gpt-oss-20b", "conditions": summaries,
        "generation_quality_and_cost": generation_summaries,
        "execution_diagnostics": run_summaries,
        "paired_comparisons": comparisons, "per_problem_macro_rates": per_problem,
        "denominator_note": "Fault IDs are deduplicated over candidate tests; denominator is the frozen sampled wrong-submission count for the 30 problems, mirroring the upstream C@k union-rate structure.",
        "limitations": ["30 post-hoc selected Codeforces problems", "subset of wrong submissions, language-filtered and stratified", "competitive-programming input generation, not industrial requirements", "prompt-only comparison cannot establish method originality"],
        "seed": 20261012, "bootstrap_replicates": 10000,
    }
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"conditions": summaries, "paired_comparisons": comparisons}, indent=2))


if __name__ == "__main__":
    main()
