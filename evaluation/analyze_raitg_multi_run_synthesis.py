"""Exploratory two-level bootstrap over independent same-model RAITG Task Manager runs.

This resamples generation runs and requirements separately so repeated
requirements are not treated as independent new benchmark items.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUNS = [
    ROOT / "results/raitg-task-manager-120b",
    ROOT / "results/raitg-task-manager-120b-repeat2",
]
ARMS = ("reqtest_traceable", "reqtest_contract", "raitg_full", "raitg_published_full")
N_BOOT = 10_000


def load_run(path: Path) -> dict:
    payload = json.loads((path / "scores-all.json").read_text(encoding="utf-8"))
    by_arm = {}
    requirements = None
    for arm in ARMS:
        if arm not in payload:
            raise ValueError(f"{path}: missing arm {arm}")
        rows = payload[arm]["requirements"]
        ids = set(rows)
        if requirements is None:
            requirements = ids
        elif ids != requirements:
            raise ValueError(f"{path}: requirement IDs differ across arms")
        by_arm[arm] = {
            req_id: {
                "valid": bool(result["valid_on_original"]),
                "score": (len(result["killed_mutants"]) / 54
                          if result["valid_on_original"] else 0.0),
            }
            for req_id, result in rows.items()
        }
    cost_path = path / "generation-cost.json"
    model = json.loads(cost_path.read_text(encoding="utf-8"))["model"] if cost_path.exists() else None
    return {"path": str(path), "model": model, "requirements": sorted(requirements or []), "arms": by_arm}


def metric(run: dict, comparison: str, req_id: str) -> tuple[float, float]:
    left, right = comparison.split("_minus_")
    a, b = run["arms"][left][req_id], run["arms"][right][req_id]
    return a["score"] - b["score"], float(a["valid"]) - float(b["valid"])


def summarize(runs: list[dict], comparison: str, rng: random.Random) -> dict:
    ids = runs[0]["requirements"]
    run_effects = []
    for run in runs:
        pair = [metric(run, comparison, req) for req in ids]
        run_effects.append({
            "mutant_score_difference": sum(x[0] for x in pair) / len(pair),
            "validity_difference": sum(x[1] for x in pair) / len(pair),
        })
    point = {
        key: sum(item[key] for item in run_effects) / len(run_effects)
        for key in ("mutant_score_difference", "validity_difference")
    }
    draws = {key: [] for key in point}
    for _ in range(N_BOOT):
        sampled_runs = [runs[rng.randrange(len(runs))] for _ in runs]
        sampled_ids = [ids[rng.randrange(len(ids))] for _ in ids]
        cells = [metric(run, comparison, req)
                 for run in sampled_runs for req in sampled_ids]
        draws["mutant_score_difference"].append(sum(x[0] for x in cells) / len(cells))
        draws["validity_difference"].append(sum(x[1] for x in cells) / len(cells))
    cis = {}
    for key, values in draws.items():
        values.sort()
        cis[key] = [values[int(0.025 * N_BOOT)], values[int(0.975 * N_BOOT)]]
    return {**point, "hierarchical_bootstrap_95pct_CI": cis,
            "per_run_effects": run_effects}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", nargs="+", type=Path, default=DEFAULT_RUNS)
    parser.add_argument("--seed", type=int, default=20261013)
    parser.add_argument("--out", type=Path, default=ROOT / "results/raitg-task-manager-two-run-synthesis.json")
    args = parser.parse_args()
    runs = [load_run(path.resolve()) for path in args.runs]
    if len(runs) < 2:
        raise ValueError("At least two independently generated runs are required")
    models = {run["model"] for run in runs}
    if len(models) > 1:
        raise ValueError(f"Runs use different models: {sorted(models)}")
    shared = set(runs[0]["requirements"])
    for run in runs[1:]:
        if set(run["requirements"]) != shared:
            raise ValueError("All runs must use the exact same requirement IDs")
    comparisons = (
        "reqtest_traceable_minus_raitg_full",
        "reqtest_contract_minus_raitg_full",
        "reqtest_traceable_minus_raitg_published_full",
        "reqtest_contract_minus_raitg_published_full",
        "reqtest_contract_minus_reqtest_traceable",
    )
    rng = random.Random(args.seed)
    result = {
        "design": "Exploratory two-level bootstrap: resample generation runs and requirements separately.",
        "run_directories": [run["path"] for run in runs],
        "model": runs[0]["model"], "n_runs": len(runs), "n_requirements_per_run": len(shared), "n_mutants": 54,
        "bootstrap_replicates": N_BOOT, "bootstrap_seed": args.seed,
        "comparisons": {name: summarize(runs, name, rng) for name in comparisons},
        "limitations": [
            "Only two generated runs on one previously used service and requirement set.",
            "The fixed published comparator is rescored in each run environment and is not a new independent generation.",
            "Intervals describe run and requirement resampling for this task set; they do not establish cross-service generalization or global originality.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.out), "runs": len(runs), "requirements": len(shared),
                      "comparisons": result["comparisons"]}, indent=2))


if __name__ == "__main__":
    main()
