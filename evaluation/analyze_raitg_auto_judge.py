"""Analyze the auxiliary Groq judge scores separately from human ratings."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evaluation.analyze_raitg_human_review import (  # noqa: E402
    CONDITION_BASELINE, CONDITION_CANDIDATE, summarize_metric,
)
from reqtest.human import RUBRIC  # noqa: E402

PACKET = ROOT / "results/raitg-four-service-120b/human-review"
SERVICES = ("httpbin", "fastapi-restful", "flaskr", "fastapi-task-manager")


def analyze(ratings_path: Path, key_path: Path, out_path: Path, replicates: int = 10_000,
            assessor: str = "Automated LLM judge; not human ratings") -> dict:
    with key_path.open(encoding="utf-8-sig", newline="") as stream:
        key_rows = list(csv.DictReader(stream))
    key = {row["item_id"]: row for row in key_rows}
    manifest = json.loads((key_path.parent / "sample-manifest.json").read_text(encoding="utf-8"))
    service_by_req = {req_id: service for service, ids in manifest["services"].items() for req_id in ids}
    scores: dict[tuple[str, str], dict[str, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    with ratings_path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            item = key.get(row["item_id"])
            if not item:
                raise ValueError(f"Unknown anonymous item ID {row['item_id']}")
            req_id = item["original_id"]
            scores[(req_id, service_by_req[req_id])][item["condition"]] = {
                metric: float(row[metric]) for metric in RUBRIC if row.get(metric)
            }
    comparisons = {}
    for metric in RUBRIC:
        paired: dict[str, dict[str, tuple[float, float]]] = defaultdict(dict)
        paired_reviewers: dict[str, dict[str, int]] = defaultdict(dict)
        for (req_id, service), methods in scores.items():
            candidate = methods.get(CONDITION_CANDIDATE, {}).get(metric)
            baseline = methods.get(CONDITION_BASELINE, {}).get(metric)
            if candidate is not None and baseline is not None:
                paired[req_id][service] = (candidate, baseline)
                paired_reviewers[service][req_id] = 1
        comparisons[metric] = summarize_metric(
            metric, paired, paired_reviewers, list(SERVICES), replicates, 20261011
        )
    result = {
        "assessment": assessor,
        "ratings_file": str(ratings_path.resolve().relative_to(ROOT)), "rated_artifacts": len(scores) * 2,
        "paired_requirements": len(scores),
        "conditions": {"candidate": CONDITION_CANDIDATE, "baseline": CONDITION_BASELINE},
        "primary_metric": "test_correctness_1_5",
        "comparisons": comparisons,
        "limitations": [
            "One automated judge pass; no inter-rater reliability estimate.",
            "Potential model and rubric bias; artifact condition was hidden but style may reveal source.",
            "Exploratory post-hoc sample of 80 requirements from four services; not confirmatory.",
            "Scores measure perceived artifact quality, not executable mutation score.",
        ],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ratings", type=Path, default=PACKET / "auto-judge/ratings.csv")
    parser.add_argument("--key", type=Path, default=PACKET / "private/unblinding-key.csv")
    parser.add_argument("--out", type=Path, default=PACKET / "auto-judge/analysis.json")
    parser.add_argument("--bootstrap", type=int, default=10_000)
    parser.add_argument("--assessor", default="Automated LLM judge; not human ratings")
    args = parser.parse_args()
    result = analyze(args.ratings, args.key, args.out, args.bootstrap, args.assessor)
    print(json.dumps({"paired_requirements": result["paired_requirements"],
                      "primary": result["comparisons"]["test_correctness_1_5"],
                      "output": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
