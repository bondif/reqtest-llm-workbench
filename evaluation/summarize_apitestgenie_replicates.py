"""Summarize three frozen APITestGenie-prompt-adapted RESTestBench runs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
RUNS = [4, 5, 6]
SEED = 20261012
N_BOOTSTRAP = 10_000


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    reports = []
    ledgers = []
    for run_id in RUNS:
        run_dir = ROOT / "results" / f"apitestgenie-prompt-fastapi-40-host-v{run_id}"
        report_path = run_dir / "COMPARISON_REPORT.json"
        ledger_path = ROOT / "results" / f"groq-budget-ledger-apitestgenie-prompt-40-v{run_id}.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        if report["adapted_apitestgenie_prompt"]["n_requirements"] != 40:
            raise SystemExit(f"v{run_id}: expected 40 requirements")
        if ledger["provider"] != "Groq" or ledger["model"] != "openai/gpt-oss-20b":
            raise SystemExit(f"v{run_id}: unexpected provider/model")
        reports.append(report)
        ledgers.append(ledger)

    ref_ids = reports[0]["adapted_apitestgenie_prompt"]["requirement_ids"]
    if any(r["adapted_apitestgenie_prompt"]["requirement_ids"] != ref_ids for r in reports):
        raise SystemExit("Runs do not have identical requirement IDs")
    trace_ids = reports[0]["comparisons"]["reqtest_traceable"]["condition"]["requirement_ids"]
    if trace_ids != ref_ids:
        raise SystemExit("ReqTest comparison does not share the same requirement IDs")

    per_run = []
    runs_prompt_scores: dict[int, dict[str, float]] = {}
    failures = []
    for run_id, report, ledger in zip(RUNS, reports, ledgers, strict=True):
        prompt = report["adapted_apitestgenie_prompt"]
        trace = report["comparisons"]["reqtest_traceable"]
        per_run.append({
            "run": f"v{run_id}",
            "valid_suites": prompt["valid_suite_count"],
            "valid_suite_rate": prompt["valid_suite_rate"],
            "requirement_equal_weighted_kill_rate": prompt["requirement_equal_weighted_kill_rate"],
            "mutants_killed": prompt["raw_mutants_killed"],
            "mutants_total": prompt["raw_mutants_total"],
            "valid_suite_fail_requirement_ids": prompt["valid_suite_fail_requirement_ids"],
            "reqtest_traceable_kill_rate": trace["condition"]["requirement_equal_weighted_kill_rate"],
            "paired_difference_reqtest_minus_prompt": trace["contrast"]["mean_difference"],
            "paired_95_ci": trace["contrast"]["ci_95_percentile"],
            "arm_cost_usd": ledger["total_cost_usd"],
            "input_tokens": ledger["input_tokens"],
            "completion_tokens": ledger["completion_tokens"],
            "report_sha256": digest(ROOT / "results" / f"apitestgenie-prompt-fastapi-40-host-v{run_id}" / "COMPARISON_REPORT.json"),
            "ledger_sha256": digest(ROOT / "results" / f"groq-budget-ledger-apitestgenie-prompt-40-v{run_id}.json"),
        })
        runs_prompt_scores[run_id] = prompt["requirement_kill_rates"]
        failures.append(set(prompt["valid_suite_fail_requirement_ids"]))

    all_three_valid = sorted(set(ref_ids) - set.union(*failures))
    any_valid = sorted(set(ref_ids) - set.intersection(*failures))
    total_scripts = 3 * len(ref_ids)
    passing_scripts = sum(x["valid_suites"] for x in per_run)
    total_killed = sum(x["mutants_killed"] for x in per_run)
    total_mutants = sum(x["mutants_total"] for x in per_run)
    avg_prompt_rate = statistics.mean(x["requirement_equal_weighted_kill_rate"] for x in per_run)
    avg_trace_rate = statistics.mean(x["reqtest_traceable_kill_rate"] for x in per_run)

    # Exploratory two-stage paired bootstrap: sample generation runs, then
    # paired requirement IDs. This is descriptive for only three runs/one API.
    rng = random.Random(SEED)
    trace_scores = reports[0]["comparisons"]["reqtest_traceable"]["condition"]["requirement_kill_rates"]
    paired_diffs = []
    for _ in range(N_BOOTSTRAP):
        sampled_runs = [rng.choice(RUNS) for _ in RUNS]
        sampled_ids = [rng.choice(ref_ids) for _ in ref_ids]
        prompt_mean = statistics.mean(
            statistics.mean(runs_prompt_scores[run][str(req)] for run in sampled_runs)
            for req in sampled_ids
        )
        trace_mean = statistics.mean(float(trace_scores[str(req)]) for req in sampled_ids)
        paired_diffs.append(trace_mean - prompt_mean)
    paired_diffs.sort()
    ci = [paired_diffs[int(.025 * N_BOOTSTRAP)], paired_diffs[int(.975 * N_BOOTSTRAP) - 1]]

    result = {
        "design": "Three independent one-call APITestGenie-public-prompt adaptations on the same frozen 40 RESTestBench requirements, compared with the same ReqTest traceable generation; no best-of-mutants selection.",
        "runs": per_run,
        "descriptive_three_run_summary": {
            "scripts_passing_valid_implementation": passing_scripts,
            "scripts_total": total_scripts,
            "script_level_validity_rate": passing_scripts / total_scripts,
            "requirements_valid_in_at_least_one_of_three": len(any_valid),
            "at_least_one_valid_requirement_ids": any_valid,
            "requirements_valid_in_all_three": len(all_three_valid),
            "all_three_valid_requirement_ids": all_three_valid,
            "mean_requirement_equal_weighted_kill_rate": avg_prompt_rate,
            "mean_reqtest_traceable_kill_rate": avg_trace_rate,
            "mean_reqtest_minus_prompt_difference": avg_trace_rate - avg_prompt_rate,
            "pooled_mutants_killed": total_killed,
            "pooled_mutants_total": total_mutants,
            "pooled_mutant_kill_rate": total_killed / total_mutants,
            "total_groq_cost_usd": sum(x["total_cost_usd"] for x in ledgers),
            "total_input_tokens": sum(x["input_tokens"] for x in ledgers),
            "total_completion_tokens": sum(x["completion_tokens"] for x in ledgers),
            "project_ledger": "results/groq-budget-total.json",
        },
        "exploratory_hierarchical_paired_bootstrap": {
            "replicates": N_BOOTSTRAP,
            "seed": SEED,
            "resampling": "three generation runs with replacement, then 40 paired requirement IDs with replacement",
            "reqtest_minus_prompt_ci_95": ci,
            "interpretation": "Exploratory only: three generations on a single service do not provide a stable estimate of generation variability or generalization.",
        },
        "limitations": [
            "The adapted arm is not APITestGenie's full system: it has no RAG here, uses a Python/pytest prompt adaptation and a different model/provider configuration.",
            "RESTestBench execution outcomes are not the same as APITestGenie's manual semantic-validity judgments.",
            "Each run uses temperature zero; calls are separately made but can remain correlated.",
            "One service and 40 requirements; no field-wide superiority or originality follows.",
            "The original preregistered single-run criterion was not met in v4, v5, or v6.",
        ],
    }
    out = ROOT / "results" / "apitestgenie-prompt-fastapi-40-three-run-summary.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    md = [
        "# APITestGenie-prompt-derived three-run summary", "",
        "Three independent single-call generations were evaluated on the same 40 requirements and 91 mutants. Each run is scored separately; no mutant-score-based candidate selection is performed.", "",
        "| Run | Valid suites | Requirement-equal-weighted kills | Mutants killed | ReqTest minus prompt (95% paired CI) | Groq cost |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for x in per_run:
        lo, hi = x["paired_95_ci"]
        md.append(f"| {x['run']} | {x['valid_suites']}/40 ({x['valid_suite_rate']:.1%}) | {x['requirement_equal_weighted_kill_rate']:.1%} | {x['mutants_killed']}/91 | {x['paired_difference_reqtest_minus_prompt']:+.1%} [{lo:+.1%}, {hi:+.1%}] | ${x['arm_cost_usd']:.8f} |")
    summary = result["descriptive_three_run_summary"]
    lo, hi = ci
    md += [
        "",
        f"Across runs, {passing_scripts}/{total_scripts} generated suites passed on the original implementation ({passing_scripts/total_scripts:.1%}); at least one of the three passed for {len(any_valid)}/40 requirements. The mean primary score was {avg_prompt_rate:.1%} for the prompt arm and {avg_trace_rate:.1%} for ReqTest traceable (descriptive paired difference {avg_trace_rate-avg_prompt_rate:+.1%}). Pooled mutants: {total_killed}/{total_mutants} ({total_killed/total_mutants:.1%}).",
        "",
        f"An exploratory two-stage paired bootstrap gives ReqTest minus prompt 95% CI [{lo:+.1%}, {hi:+.1%}]. This is not confirmatory: it samples only three generation attempts on one service. The preregistered single-run criterion was not met on any run.",
        "",
        f"Groq cost for the three arms: ${summary['total_groq_cost_usd']:.8f}. Shared project ledger: ${json.loads((ROOT / 'results/groq-budget-total.json').read_text(encoding='utf-8'))['total_cost_usd']:.8f}/$20.",
        "",
        "The results do not reproduce APITestGenie's RAG, model, evaluation oracle, or industrial APIs and do not establish general superiority or methodological originality. See `evaluation/APITESTGENIE_REPLICATE_AMENDMENT.md` for the frozen design and `apitestgenie-prompt-fastapi-40-three-run-summary.json` for run hashes and all per-run values.",
        "",
    ]
    (ROOT / "results" / "apitestgenie-prompt-fastapi-40-three-run-summary.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} and results/apitestgenie-prompt-fastapi-40-three-run-summary.md")
    print(f"Run means: prompt={avg_prompt_rate:.3f}; ReqTest={avg_trace_rate:.3f}; exploratory 95% CI=[{ci[0]:.3f}, {ci[1]:.3f}]")


if __name__ == "__main__":
    main()
