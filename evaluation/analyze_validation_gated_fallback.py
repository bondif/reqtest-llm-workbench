"""Exploratory offline analysis for ReqTest's valid-reference-gated fallback."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261012
N_BOOTSTRAP = 10_000


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    src = ROOT / "results/restestbench-fastapi-unscored-40-summary.json"
    protocol = ROOT / "evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md"
    data = json.loads(src.read_text(encoding="utf-8"))
    cases = data["per_requirement"]
    ids = [int(row["requirement_id"]) for row in cases]
    selection = []
    for row in cases:
        trace = row["traceable"]
        contract = row["contract"]
        if trace["valid_pass"]:
            selected = "traceable"
            outcomes = trace
        elif contract["valid_pass"]:
            selected = "contract_fallback"
            outcomes = contract
        else:
            selected = "invalid"
            outcomes = None
        n_mutants = int(row["mutant_count"])
        killed_ids = set(outcomes["mutant_ids_killed"]) if outcomes else set()
        kill_fraction = len(killed_ids) / n_mutants if outcomes and n_mutants else 0.0
        selection.append({
            "requirement_id": int(row["requirement_id"]),
            "selected": selected,
            "mutants_listed": n_mutants,
            "mutants_killed": len(killed_ids),
            "kill_fraction": kill_fraction,
            "killed_mutant_ids": sorted(killed_ids),
            "traceable_valid_pass": bool(trace["valid_pass"]),
            "contract_valid_pass": bool(contract["valid_pass"]),
        })

    trace_rates = {int(row["requirement_id"]): float(row["traceable"]["kill_rate_over_listed"]) for row in cases}
    fb_rates = {row["requirement_id"]: row["kill_fraction"] for row in selection}
    deltas = {req: fb_rates[req] - trace_rates[req] for req in ids}
    rng = random.Random(SEED)
    boot = sorted(statistics.mean(deltas[rng.choice(ids)] for _ in ids) for _ in range(N_BOOTSTRAP))
    ci = [boot[int(.025 * N_BOOTSTRAP)], boot[int(.975 * N_BOOTSTRAP) - 1]]
    selected_counts = {name: sum(row["selected"] == name for row in selection) for name in ["traceable", "contract_fallback", "invalid"]}
    n = len(selection)
    weighted_score = statistics.mean(row["kill_fraction"] for row in selection)
    total_killed = sum(row["mutants_killed"] for row in selection)
    total_mutants = sum(row["mutants_listed"] for row in selection)

    result = {
        "study": "post-hoc exploratory validation-gated traceable-to-contract fallback",
        "selection_rule": "select traceable if it passes on the valid service; else contract if it passes; else zero kills; no mutant outcomes used in selection",
        "n_requirements": n,
        "selected_counts": selected_counts,
        "valid_suite_rate": (n - selected_counts["invalid"]) / n,
        "requirement_equal_weighted_kill_rate": weighted_score,
        "pooled_mutants_killed": total_killed,
        "pooled_mutants_listed": total_mutants,
        "pooled_kill_rate": total_killed / total_mutants,
        "comparison_with_traceable": {
            "paired_mean_difference_fallback_minus_traceable": statistics.mean(deltas.values()),
            "requirement_clustered_bootstrap_95_ci": ci,
            "resamples": N_BOOTSTRAP,
            "seed": SEED,
        },
        "per_requirement": selection,
        "source_sha256": digest(src),
        "protocol_sha256": digest(protocol),
        "limitation": "Post-hoc analysis on known artifacts; cannot support confirmatory superiority or originality. A new held-out generation is required.",
    }
    out = ROOT / "results/validation-gated-fallback-40.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lo, hi = ci
    md = [
        "# ReqTest validation-gated fallback: exploratory 40-case analysis", "",
        "The recorded rule selects traceable when it passes the unmutated implementation, otherwise selects contract when it passes; mutant outcomes never determine selection. Since this rule was recorded after existing artifacts were available, the result is post-hoc and exploratory.", "",
        f"Selected traceable for {selected_counts['traceable']}/40 requirements, contract fallback for {selected_counts['contract_fallback']}, and neither for {selected_counts['invalid']}. Valid-suite rate: {(n-selected_counts['invalid'])/n:.1%}.", "",
        f"Requirement-equal-weighted mutant-kill rate: {weighted_score:.1%}; pooled mutants killed: {total_killed}/{total_mutants} ({total_killed/total_mutants:.1%}).",
        f"Paired difference from traceable alone: {statistics.mean(deltas.values()):+.1%}; requirement bootstrap 95% CI [{lo:+.1%}, {hi:+.1%}] ({N_BOOTSTRAP} resamples, seed {SEED}).",
        "",
        "This analysis reuses outcomes from the existing RESTestBench census. It adds no inference and does not establish confirmatory superiority or originality; the combined rule needs a new held-out evaluation and a direct comparison with execution-feedback/repair baselines.",
        "",
        "The selection rule is in `evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md`; per-requirement results and input hashes are in `validation-gated-fallback-40.json`.",
        "",
    ]
    (ROOT / "results/validation-gated-fallback-40.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Selected: {selected_counts}; valid={((n-selected_counts['invalid'])/n):.3f}; score={weighted_score:.3f}; CI=[{lo:.3f}, {hi:.3f}]")
    print("Wrote results/validation-gated-fallback-40.md and .json")


if __name__ == "__main__":
    main()
