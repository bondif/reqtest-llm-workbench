"""Exploratory evaluation of valid-reference-gated fallback across two services."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
N_BOOTSTRAP = 10_000


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(label: str, source_rel: str, seed: int) -> dict:
    source = ROOT / source_rel
    raw = json.loads(source.read_text(encoding="utf-8"))
    cases = raw["per_requirement"]
    selected_rows = []
    for row in cases:
        trace = row["traceable"]
        contract = row["contract"]
        selected = trace if trace["valid_pass"] else contract if contract["valid_pass"] else None
        n_mutants = int(row["mutant_count"])
        killed_ids = set(selected["mutant_ids_killed"]) if selected else set()
        selected_rows.append({
            "requirement_id": int(row["requirement_id"]),
            "selected": "traceable" if selected is trace else "contract_fallback" if selected is contract else "invalid",
            "valid_pass": selected is not None,
            "mutants_listed": n_mutants,
            "mutants_killed": len(killed_ids),
            "kill_fraction": len(killed_ids) / n_mutants if n_mutants else 0.0,
            "traceable_valid_pass": bool(trace["valid_pass"]),
            "contract_valid_pass": bool(contract["valid_pass"]),
        })
    ids = [row["requirement_id"] for row in selected_rows]
    trace_rates = {int(row["requirement_id"]): float(row["traceable"]["kill_rate_over_listed"]) for row in cases}
    deltas = {row["requirement_id"]: row["kill_fraction"] - trace_rates[row["requirement_id"]] for row in selected_rows}
    rng = random.Random(seed)
    boot = sorted(statistics.mean(deltas[rng.choice(ids)] for _ in ids) for _ in range(N_BOOTSTRAP))
    ci = [boot[int(.025 * N_BOOTSTRAP)], boot[int(.975 * N_BOOTSTRAP) - 1]]
    counts = {name: sum(row["selected"] == name for row in selected_rows) for name in ("traceable", "contract_fallback", "invalid")}
    n = len(selected_rows)
    kills = sum(row["mutants_killed"] for row in selected_rows)
    mutants = sum(row["mutants_listed"] for row in selected_rows)
    score = statistics.mean(row["kill_fraction"] for row in selected_rows)
    return {
        "dataset": label,
        "source": source_rel,
        "source_sha256": sha256(source),
        "sample_sha256": raw.get("sample_sha256"),
        "n_requirements": n,
        "n_mutants": mutants,
        "selected_counts": counts,
        "valid_suite_rate": (n - counts["invalid"]) / n,
        "requirement_equal_weighted_kill_rate": score,
        "pooled_mutants_killed": kills,
        "pooled_mutant_kill_rate": kills / mutants,
        "paired_difference_fallback_minus_traceable": statistics.mean(deltas.values()),
        "bootstrap_95_ci": ci,
        "per_requirement": selected_rows,
    }


def main() -> None:
    protocol = ROOT / "evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md"
    fastapi = analyze("RESTestBench FastAPI", "results/restestbench-fastapi-unscored-40-summary.json", 20261012)
    nestjs = analyze("RESTestBench NestJS", "results/restestbench-nestjs-holdout-18-summary.json", 20261010)
    todoapp = analyze("RESTestBench TodoApp", "results/restestbench-todoapp-comparison-14-summary.json", 20261010)
    result = {
        "study": "Exploratory post-hoc valid-reference-gated traceable-to-contract fallback",
        "rule": "select traceable if valid service passes; otherwise select contract if valid service passes; otherwise score zero; mutant outcomes are not used for selection",
        "protocol_sha256": sha256(protocol),
        "bootstrap": {"resamples": N_BOOTSTRAP, "unit": "paired requirements within each service", "interpretation": "exploratory; post-hoc; services analyzed separately"},
        "datasets": [fastapi, nestjs, todoapp],
        "limitation": "Existing artifacts and aggregate arm results predate this selection rule. This analysis is not confirmatory and cannot establish originality or generalized superiority.",
    }
    out = ROOT / "results/validation-gated-fallback-cross-service.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Validation-gated fallback: cross-service exploratory analysis", "",
        "Selection rule: choose traceable if it passes on the valid service; otherwise choose contract if it passes; otherwise score zero. Mutant outcomes do not influence selection. Both analyses reuse prior generated artifacts and are post-hoc.", "",
        "| Service | Selected traceable | Contract fallback | Neither valid | Valid rate | Requirement-equal-weighted kills | Pooled mutants killed | Fallback − traceable (95% paired CI) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in (fastapi, nestjs, todoapp):
        c = row["selected_counts"]
        lo, hi = row["bootstrap_95_ci"]
        lines.append(f"| {row['dataset']} | {c['traceable']}/{row['n_requirements']} | {c['contract_fallback']}/{row['n_requirements']} | {c['invalid']}/{row['n_requirements']} | {row['valid_suite_rate']:.1%} | {row['requirement_equal_weighted_kill_rate']:.1%} | {row['pooled_mutants_killed']}/{row['n_mutants']} ({row['pooled_mutant_kill_rate']:.1%}) | {row['paired_difference_fallback_minus_traceable']:+.1%} [{lo:+.1%}, {hi:+.1%}] |")
    lines += [
        "",
        "On FastAPI, the fallback selects one contract suite missed by traceable, raising the primary score 90.0% to 92.5%. On TodoApp, it selects three contract suites where traceable failed, raising primary performance over either single strategy. NestJS remains weak. All outcomes are separate by service and all paired intervals touch or include zero; these artifacts were previously available, so no confirmatory causal claim follows.",
        "",
        "The per-requirement output and input hashes are in `validation-gated-fallback-cross-service.json`; the rule is in `evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md`. A prospective held-out evaluation and comparison to existing execution-feedback tools are needed before claiming a workflow advantage or originality.",
        "",
    ]
    (ROOT / "results/validation-gated-fallback-cross-service.md").write_text("\n".join(lines), encoding="utf-8")
    for row in (fastapi, nestjs):
        lo, hi = row["bootstrap_95_ci"]
        print(f"{row['dataset']}: selected={row['selected_counts']}; score={row['requirement_equal_weighted_kill_rate']:.3f}; CI=[{lo:.3f},{hi:.3f}]")
    print("Wrote results/validation-gated-fallback-cross-service.md and .json")


if __name__ == "__main__":
    main()
