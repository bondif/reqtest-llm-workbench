"""Analyze paired ratings from the blinded ReqTest vs. published RAITG packet."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

from reqtest.human import RUBRIC, weighted_kappa

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / "results/raitg-four-service-120b/human-review"
CONDITION_CANDIDATE = "reqtest_traceable_120b"
CONDITION_BASELINE = "raitg_published_full"
METRIC_DIRECTION = {
    "requirement_coverage_1_5": "reqtest_minus_raitg; positive favors ReqTest",
    "test_correctness_1_5": "reqtest_minus_raitg; positive favors ReqTest (primary)",
    "unsupported_claims_1_5": "raitg_minus_reqtest; positive means fewer unsupported claims for ReqTest",
    "actionability_1_5": "reqtest_minus_raitg; positive favors ReqTest",
}


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load_scores(path: Path) -> tuple[dict[str, dict[str, dict[str, int]]], list[str]]:
    scores: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
    for row in load_rows(path):
        reviewer = row.get("reviewer_id", "").strip()
        item_id = row.get("item_id", "").strip()
        if not reviewer or not item_id:
            continue
        if item_id in scores[reviewer]:
            raise ValueError(f"Duplicate rating for reviewer={reviewer!r}, item={item_id!r}")
        for metric in RUBRIC:
            raw = row.get(metric, "").strip()
            if not raw:
                continue
            value = int(raw)
            if value < 1 or value > 5:
                raise ValueError(f"{metric} must be an integer from 1 to 5")
            scores[reviewer][item_id][metric] = value
    return scores, sorted(scores)


def percentile(values: list[float], p: float) -> float:
    if not values:
        raise ValueError("No bootstrap samples available")
    values = sorted(values)
    position = (len(values) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    weight = position - lower
    return values[lower] * (1 - weight) + values[upper] * weight


def summarize_metric(metric: str, paired: dict[str, dict[str, tuple[float, float]]],
                     paired_reviewers: dict[str, dict[str, int]], services: list[str],
                     replicates: int, seed: int) -> dict:
    direction = -1 if metric == "unsupported_claims_1_5" else 1
    differences: dict[str, list[tuple[str, float]]] = {}
    raw_candidate: dict[str, list[float]] = {}
    raw_baseline: dict[str, list[float]] = {}
    for service in services:
        values = []
        candidates, baselines = [], []
        for req_id, per_service in paired.items():
            if service not in per_service:
                continue
            candidate, baseline = per_service[service]
            values.append((req_id, direction * (candidate - baseline)))
            candidates.append(candidate)
            baselines.append(baseline)
        differences[service] = values
        raw_candidate[service] = candidates
        raw_baseline[service] = baselines

    present = [service for service in services if differences[service]]
    if len(present) != len(services):
        raise ValueError(f"Every service needs paired {metric} ratings; missing: "
                         f"{[service for service in services if not differences[service]]}")
    app_diffs = [sum(diff for _, diff in differences[service]) / len(differences[service])
                 for service in services]
    estimate = sum(app_diffs) / len(app_diffs)
    wins = sum(diff > 0 for service in services for _, diff in differences[service])
    ties = sum(diff == 0 for service in services for _, diff in differences[service])
    losses = sum(diff < 0 for service in services for _, diff in differences[service])

    rng = random.Random(seed)
    boot = []
    for _ in range(replicates):
        sampled_means = []
        for service in services:
            diffs = [diff for _, diff in differences[service]]
            sampled = [rng.choice(diffs) for _ in range(len(diffs))]
            sampled_means.append(sum(sampled) / len(sampled))
        boot.append(sum(sampled_means) / len(sampled_means))

    per_service = {}
    for service in services:
        cand = raw_candidate[service]
        base = raw_baseline[service]
        d = [v for _, v in differences[service]]
        per_service[service] = {
            "paired_requirements": len(d),
            "paired_reviewer_requirement_ratings": sum(paired_reviewers[service].values()),
            "reqtest_mean": sum(cand) / len(cand),
            "raitg_mean": sum(base) / len(base),
            "oriented_difference": sum(d) / len(d),
        }
    ci = [percentile(boot, 0.025), percentile(boot, 0.975)]
    return {
        "interpretation": METRIC_DIRECTION[metric],
        "equal_service_oriented_difference": estimate,
        "bootstrap_95_percentile_ci": ci,
        "per_service": per_service,
        "paired_requirement_win_tie_loss": [wins, ties, losses],
        "bootstrap_replicates": replicates,
        "bootstrap_seed": seed,
    }


def analyze(ratings_path: Path, key_path: Path, output_path: Path,
            replicates: int = 10_000, seed: int = 20261011) -> dict:
    key_rows = load_rows(key_path)
    key = {row["item_id"]: row for row in key_rows}
    if len(key) != len(key_rows):
        raise ValueError("Unblinding key contains duplicate item IDs")
    manifest_path = key_path.parent / "sample-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    service_by_requirement = {
        req_id: service for service, ids in manifest["services"].items() for req_id in ids
    }
    item_to_condition_req = {}
    for item_id, entry in key.items():
        req_id = entry["original_id"]
        condition = entry["condition"]
        if req_id not in service_by_requirement:
            raise ValueError(f"Unknown requirement ID in key: {req_id}")
        item_to_condition_req[item_id] = (condition, req_id, service_by_requirement[req_id])

    ratings, reviewers = load_scores(ratings_path)
    paired_ratings: dict[str, dict[str, dict[str, list[tuple[int, int]]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(list))
    )
    for reviewer, items in ratings.items():
        by_requirement: dict[tuple[str, str], dict[str, dict[str, int]]] = defaultdict(
            lambda: defaultdict(dict)
        )
        for item_id, metric_values in items.items():
            if item_id not in key:
                raise ValueError(f"Unknown anonymous item ID in ratings: {item_id}")
            condition, req_id, service = item_to_condition_req[item_id]
            if condition not in (CONDITION_CANDIDATE, CONDITION_BASELINE):
                raise ValueError(f"Unexpected condition in key: {condition}")
            for metric, value in metric_values.items():
                by_requirement[(req_id, service)][condition][metric] = value
        for (req_id, service), conditions in by_requirement.items():
            for metric in RUBRIC:
                candidate = conditions.get(CONDITION_CANDIDATE, {}).get(metric)
                baseline = conditions.get(CONDITION_BASELINE, {}).get(metric)
                if candidate is not None and baseline is not None:
                    paired_ratings[metric][service][req_id].append((candidate, baseline))

    services = list(manifest["services"])
    comparisons = {}
    for metric in RUBRIC:
        paired: dict[str, dict[str, tuple[float, float]]] = defaultdict(dict)
        paired_reviewers: dict[str, dict[str, int]] = defaultdict(dict)
        for service in services:
            for req_id, reviewer_pairs in paired_ratings[metric][service].items():
                candidates = [candidate for candidate, _ in reviewer_pairs]
                baselines = [baseline for _, baseline in reviewer_pairs]
                paired[req_id][service] = (
                    sum(candidates) / len(candidates), sum(baselines) / len(baselines)
                )
                paired_reviewers[service][req_id] = len(reviewer_pairs)
        comparisons[metric] = summarize_metric(
            metric, paired, paired_reviewers, services, replicates, seed
        )

    agreement = []
    for i, left in enumerate(reviewers):
        for right in reviewers[i + 1:]:
            for metric in RUBRIC:
                common = sorted(
                    item for item in set(ratings[left]) & set(ratings[right])
                    if metric in ratings[left][item] and metric in ratings[right][item]
                )
                left_values = [ratings[left][item][metric] for item in common]
                right_values = [ratings[right][item][metric] for item in common]
                agreement.append({
                    "reviewer_a": left,
                    "reviewer_b": right,
                    "metric": metric,
                    "overlapping_items": len(common),
                    "linear_weighted_cohen_kappa": weighted_kappa(left_values, right_values),
                })

    result = {
        "protocol": "evaluation/RAITG_HUMAN_REVIEW_PROTOCOL.md",
        "ratings_file": str(ratings_path),
        "reviewers": reviewers,
        "rating_rows": sum(len(items) for items in ratings.values()),
        "conditions": {"candidate": CONDITION_CANDIDATE, "baseline": CONDITION_BASELINE},
        "primary_metric": "test_correctness_1_5",
        "primary_direction": "ReqTest minus published RAITG; positive favors ReqTest",
        "comparisons": comparisons,
        "inter_rater_agreement": agreement,
        "caveat": "Post-hoc exploratory ratings of an 80-requirement sample; not confirmatory or generalizable beyond this corpus and artifact pair.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ratings", type=Path, required=True)
    parser.add_argument("--key", type=Path, default=PACKET / "private/unblinding-key.csv")
    parser.add_argument("--out", type=Path, default=PACKET / "analysis.json")
    parser.add_argument("--bootstrap", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=20261011)
    args = parser.parse_args()
    result = analyze(args.ratings, args.key, args.out, args.bootstrap, args.seed)
    print(json.dumps({
        "reviewers": result["reviewers"],
        "rating_rows": result["rating_rows"],
        "primary": result["comparisons"]["test_correctness_1_5"],
        "output": str(args.out),
    }, indent=2))


if __name__ == "__main__":
    main()
