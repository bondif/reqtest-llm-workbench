"""Exploratory paired comparison of GPT-OSS 20B and 120B on the Alloy benchmark."""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from analyze_alloy_comparison import DEFAULT_DATASET, N_BOOT, read_analyzer

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("instance_validity", "complete", "end_to_end_spec_detection")


def compare(dataset, smaller, larger, seed: int) -> dict:
    models = list(dict.fromkeys(model for model, _ in smaller))
    groups = {model: [key for key in smaller if key[0] == model] for model in models}
    def delta(key, metric):
        return larger[key][metric] - smaller[key][metric]
    per_model = {}
    overall = {}
    rng = random.Random(seed)
    for model, keys in groups.items():
        per_model[model] = {"n_requirements": len(keys), "20B": {}, "120B": {}, "difference_120B_minus_20B": {}}
        for metric in METRICS:
            per_model[model]["20B"][metric] = sum(smaller[k][metric] for k in keys) / len(keys)
            per_model[model]["120B"][metric] = sum(larger[k][metric] for k in keys) / len(keys)
            per_model[model]["difference_120B_minus_20B"][metric] = sum(delta(k, metric) for k in keys) / len(keys)
    for metric in METRICS:
        point = sum(per_model[m]["difference_120B_minus_20B"][metric] for m in models) / len(models)
        draws = []
        for _ in range(N_BOOT):
            means = []
            for model in models:
                keys = groups[model]
                picked = [keys[rng.randrange(len(keys))] for _ in keys]
                means.append(sum(delta(key, metric) for key in picked) / len(picked))
            draws.append(sum(means) / len(means))
        draws.sort()
        overall[metric] = {
            "model_balanced_difference_120B_minus_20B": point,
            "stratified_paired_bootstrap_95pct_CI": [draws[int(.025*N_BOOT)], draws[int(.975*N_BOOT)]],
            "20B_mean": sum(per_model[m]["20B"][metric] for m in models)/len(models),
            "120B_mean": sum(per_model[m]["120B"][metric] for m in models)/len(models),
        }
    wins = ties = losses = 0
    for key in smaller:
        a, b = smaller[key]["instance_validity"], larger[key]["instance_validity"]
        wins += b > a
        ties += b == a
        losses += b < a
    return {"n_models": len(models), "n_requirements": len(smaller), "bootstrap_replicates": N_BOOT,
            "metrics": overall, "per_model": per_model,
            "paired_validity_win_tie_loss_120B_vs_20B": {"120B_wins": wins, "ties": ties, "120B_losses": losses}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("smaller", type=Path, help="GPT-OSS 20B analyzer TSV")
    parser.add_argument("larger", type=Path, help="GPT-OSS 120B analyzer TSV")
    parser.add_argument("--seed", type=int, default=20261015)
    parser.add_argument("--out", type=Path, default=ROOT / "results/alloy-formal-evaluation/model-size-analysis.json")
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf8"))
    a = read_analyzer(args.smaller, dataset)
    b = read_analyzer(args.larger, dataset)
    if set(a) != set(b):
        raise ValueError("model-size analyzer outputs differ on requirement IDs")
    result = {"design": "Exploratory model-size comparison; paired requirement bootstrap stratified by Alloy model.",
              "smaller_model_analyzer": str(args.smaller), "larger_model_analyzer": str(args.larger),
              "seed": args.seed, "limitations": ["One benchmark, one generation per condition and model.",
              "GPT-OSS 120B comparison was added after the 20B run and is exploratory.",
              "Model-size differences cannot establish method novelty or superiority to the published GPT-5 artifact."],
              "summary": compare(dataset, a, b, args.seed)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps({"out": str(args.out), "summary": result["summary"]}, indent=2))


if __name__ == "__main__":
    main()
