"""Recompute the frozen paired 40-requirement APITestGenie-prompt comparison."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROMPT = ROOT / "results/apitestgenie-prompt-fastapi-40-host-v3/fastapi/evaluation_results.json"
DEFAULT_TRACEABLE = ROOT / "results/restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi/evaluation_results.json"
DEFAULT_CONTRACT = ROOT / "results/restestbench-fastapi-unscored-40/reqtest_contract20/fastapi/evaluation_results.json"
DEFAULT_GOLDEN = ROOT / "results/restestbench-fastapi-unscored-40/golden-host-validation/fastapi/evaluation_results.json"
N_BOOTSTRAP = 10_000
SEED = 20261012


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def vectors(data: dict[str, Any]) -> tuple[list[int], list[float], list[bool], list[dict[str, Any]]]:
    rows = sorted(data["requirements"], key=lambda row: int(row["requirement_id"]))
    ids = [int(row["requirement_id"]) for row in rows]
    rates = []
    valid = []
    for row in rows:
        n = int(row["num_mutants"])
        killed = len(row["valid_test"].get("mutants_killed", []))
        # RESTestBench scoring treats suites failing on the unmutated service as zero kills.
        rates.append(killed / n if n else 0.0)
        valid.append(bool(row["valid_test"].get("passes_on_valid", False)))
    return ids, rates, valid, rows


def paired_bootstrap(left: list[float], right: list[float], seed: int = SEED) -> dict[str, Any]:
    """Percentile bootstrap of the requirement-paired (left - right) differences."""
    diffs = [a - b for a, b in zip(left, right, strict=True)]
    rng = random.Random(seed)
    samples = sorted(
        sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs)
        for _ in range(N_BOOTSTRAP)
    )
    return {
        "mean_difference": statistics.mean(diffs),
        "ci_95_percentile": [samples[int(0.025 * N_BOOTSTRAP)], samples[int(0.975 * N_BOOTSTRAP)]],
        "bootstrap_replicates": N_BOOTSTRAP,
        "seed": seed,
    }


def summarize(path: Path) -> dict[str, Any]:
    data = load(path)
    ids, rates, valid, rows = vectors(data)
    mutant_n = sum(int(row["num_mutants"]) for row in rows)
    mutant_kills = sum(len(row["valid_test"].get("mutants_killed", [])) for row in rows)
    conditional_n = sum(int(row["num_mutants"]) for row, ok in zip(rows, valid, strict=True) if ok)
    conditional_kills = sum(
        len(row["valid_test"].get("mutants_killed", []))
        for row, ok in zip(rows, valid, strict=True)
        if ok
    )
    return {
        "n_requirements": len(ids),
        "requirement_ids": ids,
        "valid_suite_count": sum(valid),
        "valid_suite_rate": sum(valid) / len(valid),
        "valid_suite_fail_requirement_ids": [i for i, ok in zip(ids, valid, strict=True) if not ok],
        "requirement_equal_weighted_kill_rate": statistics.mean(rates),
        "raw_mutants_killed": mutant_kills,
        "raw_mutants_total": mutant_n,
        "pooled_kill_rate": mutant_kills / mutant_n if mutant_n else 0.0,
        "mutants_in_valid_suites": conditional_n,
        "kills_in_valid_suites": conditional_kills,
        "conditional_kill_rate_given_valid_suite": conditional_kills / conditional_n if conditional_n else 0.0,
        "requirement_kill_rates": {str(i): rate for i, rate in zip(ids, rates, strict=True)},
        "evaluation_summary": data.get("summary", {}),
    }


def compare(primary_path: Path, comparator_path: Path, label: str) -> dict[str, Any]:
    primary = summarize(primary_path)
    comparator = summarize(comparator_path)
    if primary["requirement_ids"] != comparator["requirement_ids"]:
        raise ValueError(f"Requirement IDs differ for {label}")
    paired = paired_bootstrap(
        [primary["requirement_kill_rates"][str(i)] for i in primary["requirement_ids"]],
        [comparator["requirement_kill_rates"][str(i)] for i in comparator["requirement_ids"]],
    )
    paired["contrast"] = f"{label} minus APITestGenie-prompt-derived"
    paired["valid_suite_rate_difference"] = primary["valid_suite_rate"] - comparator["valid_suite_rate"]
    return {"condition": primary, "reference": comparator, "contrast": paired}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", type=Path, default=DEFAULT_PROMPT)
    parser.add_argument("--traceable", type=Path, default=DEFAULT_TRACEABLE)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--golden", type=Path, default=DEFAULT_GOLDEN)
    parser.add_argument("--arm-ledger", type=Path, default=None, help="Per-arm Groq cost ledger; defaults from the run directory")
    parser.add_argument("--out", type=Path, default=None, help="Report path; defaults to COMPARISON_REPORT.json beside --prompt")
    args = parser.parse_args()
    if args.out is None:
        args.out = args.prompt.parent.parent / "COMPARISON_REPORT.json"
    if args.arm_ledger is None:
        ledger_suffix = "-v4" if "host-v4" in str(args.prompt) else ""
        args.arm_ledger = ROOT / f"results/groq-budget-ledger-apitestgenie-prompt-40{ledger_suffix}.json"

    prompt = summarize(args.prompt)
    comparisons = {
        "reqtest_traceable": compare(args.traceable, args.prompt, "ReqTest traceable"),
        "reqtest_contract_secondary": compare(args.contract, args.prompt, "ReqTest contract"),
        "restestbench_golden_reference": compare(args.golden, args.prompt, "RESTestBench golden reference"),
    }
    run_dir = args.prompt.parent
    audit_paths = sorted((run_dir / "generated_tests").glob("req_*/test.prompt-audit.json"))
    audits = [load(path) for path in audit_paths]
    if len(audits) != prompt["n_requirements"]:
        raise ValueError(f"Expected {prompt['n_requirements']} prompt audits, found {len(audits)}")
    model_names = sorted({str(audit.get("model", "unknown")) for audit in audits})
    temperatures = sorted({audit.get("temperature") for audit in audits}, key=str)
    budget = load(ROOT / "results/groq-budget-total.json")
    inference = {
        "provider": "Groq",
        "calls": len(audits),
        "models": model_names,
        "temperatures": temperatures,
        "input_tokens": sum(int(audit.get("usage", {}).get("prompt_tokens", 0)) for audit in audits),
        "completion_tokens": sum(int(audit.get("usage", {}).get("completion_tokens", 0)) for audit in audits),
        "usage_reported_latency_seconds_total": sum(float(audit.get("latency_seconds", 0)) for audit in audits),
        "usage_reported_latency_seconds_mean": statistics.mean(float(audit.get("latency_seconds", 0)) for audit in audits),
        "runner_generation_time_seconds_total": sum(float(row.get("generation_time_seconds", 0)) for row in load(run_dir / "generation_manifest.json")["tests"]),
        "actual_cost_usd": float(load(args.arm_ledger)["total_cost_usd"]),
        "project_budget": {
            "total_cost_usd": float(budget["total_cost_usd"]),
            "budget_limit_usd": float(budget["budget_limit_usd"]),
            "remaining_usd": float(budget["budget_limit_usd"] - budget["total_cost_usd"]),
            "pending_reservations": len(budget.get("pending_reservations", [])),
        },
    }
    source_files = {
        "published_prompt_template": ROOT / "integrations/apitestgenie/src/generate.py",
        "restestbench_adapter": ROOT / "integrations/restestbench/apitestgenie_prompt_tool.py",
        "sample_manifest": ROOT / "results/restestbench-fastapi-unscored-sample-40.json",
        "frozen_protocol": ROOT / "evaluation/APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md",
    }
    report = {
        "design": "Frozen paired, same-model, 40-requirement RESTestBench FastAPI comparison; a failed-on-valid suite receives zero kills.",
        "primary_outcome": "requirement-equal-weighted mutation-kill rate (mean of each requirement's killed-mutant fraction)",
        "bootstrap": {"replicates": N_BOOTSTRAP, "seed": SEED, "unit": "paired requirement IDs", "interval": "percentile 95%"},
        "adapted_apitestgenie_prompt": prompt,
        "comparisons": comparisons,
        "inference": inference,
        "prompt_audit_by_requirement": {
            audit_path.parent.name.removeprefix("req_"): {
                "prompt_sha256": audit.get("prompt_sha256"),
                "requirement_sha256": audit.get("requirement_sha256"),
                "spec_sha256": audit.get("spec_sha256"),
            }
            for audit_path, audit in zip(audit_paths, audits, strict=True)
        },
        "decision": {
            "narrow_traceable_superiority_criterion_met": (
                comparisons["reqtest_traceable"]["contrast"]["ci_95_percentile"][0] > 0
                and comparisons["reqtest_traceable"]["contrast"]["valid_suite_rate_difference"] >= 0
            ),
            "interpretation": "This criterion concerns only the frozen prompt-derived comparison; it does not establish originality or superiority to APITestGenie's full published system.",
        },
        "artifact_sha256": {
            "prompt_evaluation": digest(args.prompt),
            "traceable_evaluation": digest(args.traceable),
            "contract_evaluation": digest(args.contract),
        "golden_evaluation": digest(args.golden),
        "prompt_arm_cost_ledger": digest(args.arm_ledger),
        },
        "source_and_input_sha256": {key: digest(path) for key, path in source_files.items()},
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    trace = comparisons["reqtest_traceable"]
    contract = comparisons["reqtest_contract_secondary"]
    golden = comparisons["restestbench_golden_reference"]
    lines = [
        "# APITestGenie-prompt-derived 40-case comparison",
        "",
        "This is a same-model comparison of an adapted public APITestGenie prompt template, not a reproduction of APITestGenie's full paper system. The protocol and limitations are documented in `evaluation/APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md`.",
        "",
        "## Results",
        "",
        "| Condition | Requirements passing on valid service | Requirement-equal-weighted kill rate | Raw mutants killed | Conditional kill rate among valid suites |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, result in [
        ("APITestGenie prompt-derived", prompt),
        ("ReqTest traceable", trace["condition"]),
        ("ReqTest contract (secondary)", contract["condition"]),
        ("RESTestBench golden (reference)", golden["condition"]),
    ]:
        lines.append(
            f"| {label} | {result['valid_suite_count']}/40 ({result['valid_suite_rate']:.1%}) | "
            f"{result['requirement_equal_weighted_kill_rate']:.1%} | "
            f"{result['raw_mutants_killed']}/{result['raw_mutants_total']} | "
            f"{result['conditional_kill_rate_given_valid_suite']:.1%} "
            f"({result['kills_in_valid_suites']}/{result['mutants_in_valid_suites']}) |"
        )
    lo, hi = trace["contrast"]["ci_95_percentile"]
    lines += [
        "",
        "Primary paired contrast (ReqTest traceable minus APITestGenie prompt-derived): "
        f"{trace['contrast']['mean_difference']:+.1%}; requirement bootstrap 95% CI [{lo:+.1%}, {hi:+.1%}] "
        f"(10,000 resamples; seed {SEED}). Valid-suite-rate difference: "
        f"{trace['contrast']['valid_suite_rate_difference']:+.1%}.",
        "",
        "## Interpretation",
        "",
        ("The prespecified narrow comparison criterion is met if the paired interval is entirely above zero and ReqTest's valid-suite rate is no lower. "
         + ("This run meets that narrow criterion on this fixed sample and model. " if report["decision"]["narrow_traceable_superiority_criterion_met"] else "This run does not meet that narrow criterion: the paired interval includes zero. ")
         + "It does not establish methodological originality, a general advantage, or superiority over APITestGenie's full RAG-enabled, multi-attempt system or its industrial study."),
        "",
        "The prompt-derived condition generated 40 suites. Its failure-on-valid cases remain in the denominator and receive zero kills under the official scoring rule. The conditional kill rate is diagnostic only and must not replace the primary score. Contract and golden comparisons are secondary/reference results, not post-hoc primary selection.",
        "",
        f"The prompt-derived arm used {inference['calls']} Groq calls with {', '.join(model_names)} at temperature {temperatures[0]}; actual charged cost was ${inference['actual_cost_usd']:.8f}. The project ledger records ${inference['project_budget']['total_cost_usd']:.8f} of its ${inference['project_budget']['budget_limit_usd']:.2f} cap. Input/completion tokens: {inference['input_tokens']:,}/{inference['completion_tokens']:,}. Mean reported request latency was {inference['usage_reported_latency_seconds_mean']:.2f} seconds; aggregate runner generation time was {inference['runner_generation_time_seconds_total']:.1f} seconds.",
        "",
        "## Reproduction",
        "",
        "Run `python evaluation/analyze_apitestgenie_fastapi_40.py` from the project root. The machine-readable results, bootstrap metadata, input hashes, and per-requirement values are in `COMPARISON_REPORT.json`.",
        "",
    ]
    report_md = args.out.with_suffix(".md")
    report_md.write_text("\n".join(lines), encoding="utf-8")
    # ``args.out`` may be supplied relative to the caller's working directory;
    # resolve both paths before presenting them to avoid a post-write exception.
    print(f"Wrote {args.out.resolve().relative_to(ROOT.resolve())} and {report_md.resolve().relative_to(ROOT.resolve())}")
    print(f"Primary ReqTest traceable contrast: {trace['contrast']['mean_difference']:+.4f}; 95% CI [{lo:+.4f}, {hi:+.4f}]")
    print(f"Valid suite rates: prompt={prompt['valid_suite_count']}/40, traceable={trace['condition']['valid_suite_count']}/40")
    print(f"Narrow criterion met: {report['decision']['narrow_traceable_superiority_criterion_met']}")


if __name__ == "__main__":
    main()
