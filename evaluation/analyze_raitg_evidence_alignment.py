"""Explore alignment between blinded artifact ratings and execution outcomes.

The paired scores assess perceived artifact quality; execution validity and
mutant detection are distinct criteria. This analysis is descriptive and does
not treat a language-model judge as a human reference oracle.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / "results/raitg-four-service-120b/human-review"
RESULTS = ROOT / "results/raitg-four-service-120b"
RUBRIC = "test_correctness_1_5"
MAP_CONDITION = {
    "reqtest_traceable_120b": "reqtest_traceable",
    "raitg_published_full": "raitg_published_full",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        average_rank = ((i + 1) + j) / 2
        for k in order[i:j]:
            result[k] = average_rank
        i = j
    return result


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3:
        return None
    mx, my = sum(x) / len(x), sum(y) / len(y)
    dx, dy = [v - mx for v in x], [v - my for v in y]
    sx = sum(v * v for v in dx)
    sy = sum(v * v for v in dy)
    if sx == 0 or sy == 0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / (sx * sy) ** 0.5


def spearman(rows: list[dict]) -> float | None:
    if len(rows) < 3:
        return None
    ranked_rating = ranks([float(r["rating"]) for r in rows])
    ranked_outcome = ranks([float(r["outcome"]) for r in rows])
    return pearson(ranked_rating, ranked_outcome)


def adjusted_spearman(rows: list[dict]) -> float | None:
    """Rank correlation after centering ranks within service × method strata."""
    if len(rows) < 3:
        return None
    x = ranks([float(r["rating"]) for r in rows])
    y = ranks([float(r["outcome"]) for r in rows])
    strata: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        strata[(row["service"], row["method"])].append(i)
    for indices in strata.values():
        mx = sum(x[i] for i in indices) / len(indices)
        my = sum(y[i] for i in indices) / len(indices)
        for i in indices:
            x[i] -= mx
            y[i] -= my
    return pearson(x, y)


def percentile(values: list[float], p: float) -> float:
    values = sorted(values)
    pos = (len(values) - 1) * p
    lo, hi = int(pos), min(int(pos) + 1, len(values) - 1)
    return values[lo] * (1 - (pos - lo)) + values[hi] * (pos - lo)


def summarize_correlation(records: list[dict], services: list[str], seed: int,
                           replicates: int) -> dict:
    estimate = spearman(records)
    adjusted = adjusted_spearman(records)
    rng = random.Random(seed)
    by_service: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in records:
        by_service[row["service"]][row["requirement_id"]].append(row)
    boot_raw = []
    boot_adjusted = []
    if estimate is not None or adjusted is not None:
        for _ in range(replicates):
            sample = []
            for service in services:
                reqs = by_service[service]
                ids = list(reqs)
                for req_id in (rng.choice(ids) for _ in ids):
                    sample.extend(reqs[req_id])
            raw_value = spearman(sample)
            adjusted_value = adjusted_spearman(sample)
            if raw_value is not None:
                boot_raw.append(raw_value)
            if adjusted_value is not None:
                boot_adjusted.append(adjusted_value)
    return {
        "spearman_rho": estimate,
        "raw_pooled_cluster_bootstrap_95_percentile_ci": [percentile(boot_raw, .025), percentile(boot_raw, .975)] if boot_raw else None,
        "service_method_adjusted_rank_correlation": adjusted,
        "adjusted_cluster_bootstrap_95_percentile_ci": [percentile(boot_adjusted, .025), percentile(boot_adjusted, .975)] if boot_adjusted else None,
        "artifact_count": len(records),
        "requirements": len({r["requirement_id"] for r in records}),
        "bootstrap_replicates": len(boot_adjusted),
    }


def analyze(ratings_path: Path, output_path: Path, replicates: int = 10_000) -> dict:
    key = {r["item_id"]: r for r in read_csv(PACKET / "private/unblinding-key.csv")}
    manifest = json.loads((PACKET / "private/sample-manifest.json").read_text(encoding="utf-8"))
    service_by_req = {req: service for service, ids in manifest["services"].items() for req in ids}
    outcomes = {}
    for row in read_csv(RESULTS / "per-requirement-metrics.csv"):
        arm = row["arm"]
        if arm in {"reqtest_traceable", "raitg_published_full"}:
            outcomes[(row["service"], row["requirement_id"], arm)] = {
                "valid": float(row["valid_on_original"]),
                "mutation_score": float(row["requirement_mutant_score"]),
            }
    rating_lists: dict[str, list[float]] = defaultdict(list)
    for row in read_csv(ratings_path):
        try:
            rating_lists[row["item_id"]].append(float(row[RUBRIC]))
        except (KeyError, ValueError):
            continue

    records = []
    for item_id, ratings in rating_lists.items():
        mapping = key.get(item_id)
        if not mapping or mapping["condition"] not in MAP_CONDITION:
            continue
        req_id = mapping["original_id"]
        service = service_by_req[req_id]
        method = MAP_CONDITION[mapping["condition"]]
        outcome = outcomes.get((service, req_id, method))
        if outcome is None:
            continue
        row = {"item_id": item_id, "requirement_id": req_id, "service": service,
               "method": method, "rating": sum(ratings) / len(ratings), **outcome}
        records.append(row)

    services = list(manifest["services"])
    correlations = {}
    for dimension, field in (("original_service_validity", "valid"),
                             ("requirement_mutant_score", "mutation_score")):
        for group in ("all", *MAP_CONDITION.values()):
            subset = [dict(r, outcome=r[field]) for r in records
                      if group == "all" or r["method"] == group]
            correlations[f"{dimension}:{group}"] = summarize_correlation(
                subset, services, seed=20261011, replicates=replicates
            )

    valid_ratings = [r["rating"] for r in records if r["valid"] == 1]
    invalid_ratings = [r["rating"] for r in records if r["valid"] == 0]
    killed_ratings = [r["rating"] for r in records if r["mutation_score"] > 0]
    no_kill_ratings = [r["rating"] for r in records if r["mutation_score"] == 0]
    def mean(xs: list[float]) -> float | None:
        return sum(xs) / len(xs) if xs else None

    result = {
        "analysis": "Exploratory association; no causal interpretation.",
        "rating_source": "Automated Groq GPT-OSS 20B judge" if "auto-judge" in str(ratings_path) else "Blinded reviewer ratings",
        "rating_metric": RUBRIC,
        "outcome_sources": {"validity": "execution on original service", "mutation_score": "requirement-attributed named mutant kills / all listed service mutants"},
        "artifacts_joined": len(records),
        "requirements_joined": len({r["requirement_id"] for r in records}),
        "correlations": correlations,
        "mean_correctness_by_execution_status": {
            "original_pass": {"n": len(valid_ratings), "mean": mean(valid_ratings)},
            "original_fail": {"n": len(invalid_ratings), "mean": mean(invalid_ratings)},
            "at_least_one_named_mutant_killed": {"n": len(killed_ratings), "mean": mean(killed_ratings)},
            "no_named_mutants_killed": {"n": len(no_kill_ratings), "mean": mean(no_kill_ratings)},
        },
        "limitations": [
            "This sample contains one generated artifact per requirement and method; bootstrap intervals cover within-corpus requirement variation, not projects or model seeds.",
            "Mutation score and original-service validity are operational proxies, not an independent oracle for all requirement semantics.",
            "The adjusted rank association is descriptive and controls only the observed service and artifact-condition strata.",
            "Automated ratings are one model judge, not human labels. Use two-rater human CSV as input when available.",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ratings", type=Path, default=PACKET / "auto-judge/ratings.csv")
    parser.add_argument("--out", type=Path, default=PACKET / "auto-judge/evidence-alignment.json")
    parser.add_argument("--bootstrap", type=int, default=10_000)
    args = parser.parse_args()
    result = analyze(args.ratings, args.out, args.bootstrap)
    print(json.dumps({"artifacts_joined": result["artifacts_joined"],
                      "validity_rho": result["correlations"]["original_service_validity:all"],
                      "mutation_rho": result["correlations"]["requirement_mutant_score:all"],
                      "out": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
