"""Paired model-stratified analysis of Alloy benchmark analyzer outputs."""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = ROOT / "data/cache/alloy-llm-testing/prepare/results/dataset.json"
N_BOOT = 10_000


def read_analyzer(path: Path, dataset: list[dict]) -> dict[tuple[str, str], dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("Requirement\tInput\tOutput\t")), None)
    if start is None:
        raise ValueError(f"No analyzer TSV header found in {path}")
    data_lines = lines[start + 1:]
    rows = []
    for line in data_lines:
        cells = next(csv.reader([line], delimiter="\t"))
        if not cells or cells[0].lower().endswith("totals") or cells[0] == "Totals":
            continue
        if len(cells) < 14:
            continue
        rows.append(cells)
    expected = [(x["example"], r["description"], r["pred"]) for x in dataset for r in x["requirements"]]
    if len(rows) != len(expected):
        raise ValueError(f"{path}: expected {len(expected)} requirement rows, found {len(rows)}")
    output = {}
    for cells, (model, description, pred) in zip(rows, expected):
        try:
            generated, valid, complete = int(cells[4]), int(cells[8]), int(cells[10])
            wrong, misses = int(cells[11] or 0), int(cells[12] or 0)
        except ValueError as exc:
            raise ValueError(f"Unparseable metric row for {model} / {description}") from exc
        if generated and not 0 <= valid <= generated:
            raise ValueError("valid instance count outside generated range")
        detection = ((wrong - misses) / wrong) if wrong and complete else 0.0
        output[(model, pred)] = {
            "description": description, "generated": generated, "valid": valid,
            "instance_validity": valid / generated if generated else 0.0,
            "complete": complete, "wrong_specs": wrong, "misses": misses,
            "end_to_end_spec_detection": detection,
        }
    return output


def summarize(values: dict, baseline: dict, traceable: dict, rng: random.Random) -> dict:
    models = list(dict.fromkeys(model for model, _ in values))
    groups = {model: [key for key in values if key[0] == model] for model in models}
    metrics = ("instance_validity", "complete", "end_to_end_spec_detection")
    def delta(key, metric):
        return traceable[key][metric] - baseline[key][metric]
    per_model = {}
    for model, keys in groups.items():
        per_model[model] = {
            "n_requirements": len(keys),
            "basic": {m: sum(baseline[k][m] for k in keys) / len(keys) for m in metrics},
            "traceable": {m: sum(traceable[k][m] for k in keys) / len(keys) for m in metrics},
            "difference": {m: sum(delta(k, m) for k in keys) / len(keys) for m in metrics},
        }
    overall = {}
    for metric in metrics:
        point = sum(per_model[m]["difference"][metric] for m in models) / len(models)
        draws = []
        for _ in range(N_BOOT):
            model_means = []
            for model in models:
                keys = groups[model]
                picked = [keys[rng.randrange(len(keys))] for _ in keys]
                model_means.append(sum(delta(key, metric) for key in picked) / len(picked))
            draws.append(sum(model_means) / len(model_means))
        draws.sort()
        overall[metric] = {
            "model_balanced_difference": point,
            "stratified_paired_bootstrap_95pct_CI": [draws[int(.025 * N_BOOT)], draws[int(.975 * N_BOOT)]],
            "basic_mean": sum(per_model[m]["basic"][metric] for m in models) / len(models),
            "traceable_mean": sum(per_model[m]["traceable"][metric] for m in models) / len(models),
        }
    wins = ties = losses = 0
    for key in values:
        a, b = baseline[key]["instance_validity"], traceable[key]["instance_validity"]
        wins += b > a
        ties += b == a
        losses += b < a
    return {"n_models": len(models), "n_requirements": len(values), "bootstrap_replicates": N_BOOT,
            "metrics": overall, "per_model": per_model,
            "paired_validity_win_tie_loss": {"traceable_wins": wins, "ties": ties, "losses": losses}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("basic_analyzer", type=Path)
    parser.add_argument("traceable_analyzer", type=Path)
    parser.add_argument("--seed", type=int, default=20261015)
    parser.add_argument("--out", type=Path, default=ROOT / "results/alloy-formal-evaluation/analysis.json")
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    basic = read_analyzer(args.basic_analyzer, dataset)
    traceable = read_analyzer(args.traceable_analyzer, dataset)
    if set(basic) != set(traceable):
        raise ValueError("Basic and traceable analyzer outputs do not match on requirement IDs")
    result = {"design": "Exploratory paired comparison; requirement bootstrap stratified by model; failures count zero valid; complete requires six generated and six oracle-valid instances.",
              "dataset": str(args.dataset), "bootstrap_seed": args.seed,
              "basic_analyzer": str(args.basic_analyzer), "traceable_analyzer": str(args.traceable_analyzer),
              "summary": summarize(basic, basic, traceable, random.Random(args.seed)),
              "limitations": ["Four Alloy models and 43 requirements from one prior-work benchmark.",
                              "Both arms request the same JSON contract in the prompt and use identical local validation; provider-constrained JSON mode was disabled after Groq validation failures.",
                              "Traceability condition differs by the per-instance evidence instruction; it is not the paper's original unstructured prompt.",
                              "Only one requirement is complete in traceable and none in basic, making erroneous-specification detection descriptive and unstable.",
                              "This evaluates an existing task and cannot establish method novelty."]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(args.out), "summary": result["summary"]}, indent=2))


if __name__ == "__main__":
    main()
