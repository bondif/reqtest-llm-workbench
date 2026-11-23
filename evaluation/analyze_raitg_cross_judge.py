"""Compare two automated judges; never label this human inter-rater reliability."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.human import RUBRIC, weighted_kappa
from evaluation.analyze_raitg_evidence_alignment import ranks, pearson

PACKET = ROOT / "results/raitg-four-service-120b/human-review"


def load(path: Path) -> dict[str, dict[str, int]]:
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            result[row["item_id"]] = {m: int(row[m]) for m in RUBRIC}
    return result


def analyze(left_path: Path, right_path: Path, out: Path) -> dict:
    left, right = load(left_path), load(right_path)
    common = sorted(set(left) & set(right))
    metrics = {}
    for metric in RUBRIC:
        a = [left[i][metric] for i in common]
        b = [right[i][metric] for i in common]
        metrics[metric] = {
            "linear_weighted_cohen_kappa": weighted_kappa(a, b),
            "exact_agreement": sum(x == y for x, y in zip(a, b)) / len(common),
            "within_one_point_agreement": sum(abs(x-y) <= 1 for x, y in zip(a, b)) / len(common),
            "mean_gpt_oss_20b": sum(a) / len(a),
            "mean_qwen_38_27b": sum(b) / len(b),
            "spearman_item_score_correlation": pearson(ranks([float(x) for x in a]), ranks([float(x) for x in b])),
            "overlapping_artifacts": len(common),
        }
    gpt_analysis = json.loads((PACKET / "auto-judge/analysis.json").read_text(encoding="utf-8"))
    qwen_analysis = json.loads((PACKET / "auto-judge-qwen38/analysis.json").read_text(encoding="utf-8"))
    gpt_primary = gpt_analysis["comparisons"]["test_correctness_1_5"]
    qwen_primary = qwen_analysis["comparisons"]["test_correctness_1_5"]
    result = {
        "interpretation": "Cross-model automated judge agreement only; not human inter-rater reliability.",
        "gpt_oss_20b_ratings": str(left_path.resolve().relative_to(ROOT)),
        "qwen_38_27b_ratings": str(right_path.resolve().relative_to(ROOT)),
        "common_artifacts": len(common),
        "rubric_agreement": metrics,
        "paired_primary_comparison": {
            "gpt_oss_20b": {"difference": gpt_primary["equal_service_oriented_difference"],
                             "ci": gpt_primary["bootstrap_95_percentile_ci"],
                             "win_tie_loss": gpt_primary["paired_requirement_win_tie_loss"]},
            "qwen_38_27b": {"difference": qwen_primary["equal_service_oriented_difference"],
                            "ci": qwen_primary["bootstrap_95_percentile_ci"],
                            "win_tie_loss": qwen_primary["paired_requirement_win_tie_loss"]},
        },
        "limitations": [
            "Both assessors are LLMs; agreement does not substitute for human reviewers.",
            "Potential shared rubric and training-data biases remain.",
            "A post-hoc sample from four services in one benchmark release; no project or seed replication.",
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--left", type=Path, default=PACKET / "auto-judge/ratings.csv")
    parser.add_argument("--right", type=Path, default=PACKET / "auto-judge-qwen38/ratings.csv")
    parser.add_argument("--out", type=Path, default=PACKET / "cross-judge-analysis.json")
    args = parser.parse_args()
    result = analyze(args.left, args.right, args.out)
    print(json.dumps({"common_artifacts": result["common_artifacts"],
                      "correctness_agreement": result["rubric_agreement"]["test_correctness_1_5"],
                      "paired_primary": result["paired_primary_comparison"],
                      "out": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
