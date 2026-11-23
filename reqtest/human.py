"""Summaries and linear-weighted Cohen kappa for blinded reviewer CSVs."""
from __future__ import annotations

import csv
import itertools
import random
from collections import Counter
from pathlib import Path

RUBRIC = ("requirement_coverage_1_5", "test_correctness_1_5", "unsupported_claims_1_5", "actionability_1_5")


def weighted_kappa(left, right, categories=range(1, 6)):
    if not left:
        return None
    cats = list(categories)
    n = len(left)
    observed = sum(1 - abs(x - y) / (len(cats) - 1) for x, y in zip(left, right)) / n
    ca, cb = Counter(left), Counter(right)
    expected = sum((ca[a] / n) * (cb[b] / n) * (1 - abs(a - b) / (len(cats) - 1)) for a in cats for b in cats)
    return (observed - expected) / (1 - expected) if expected < 1 else None


def analyze_annotations(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ratings = []
    for row in rows:
        try:
            score = {metric: int(row[metric]) for metric in RUBRIC if row.get(metric, "").strip()}
        except ValueError as exc:
            raise ValueError("Reviewer scores must be integers from 1 to 5") from exc
        if any(not 1 <= value <= 5 for value in score.values()):
            raise ValueError("Reviewer scores must be integers from 1 to 5")
        if row.get("reviewer_id", "").strip():
            ratings.append({"id": row.get("item_id", ""), "reviewer": row["reviewer_id"].strip(), "scores": score})
    summaries = {}
    for metric in RUBRIC:
        values = [r["scores"][metric] for r in ratings if metric in r["scores"]]
        summaries[metric] = {"n": len(values), "mean": sum(values) / len(values) if values else None}
    agreement = []
    reviewers = sorted({r["reviewer"] for r in ratings})
    for a, b in itertools.combinations(reviewers, 2):
        for metric in RUBRIC:
            aa = {r["id"]: r["scores"][metric] for r in ratings if r["reviewer"] == a and metric in r["scores"]}
            bb = {r["id"]: r["scores"][metric] for r in ratings if r["reviewer"] == b and metric in r["scores"]}
            common = sorted(aa.keys() & bb.keys())
            agreement.append({"reviewer_a": a, "reviewer_b": b, "metric": metric, "paired_items": len(common),
                              "linear_weighted_cohen_kappa": weighted_kappa([aa[i] for i in common], [bb[i] for i in common])})
    return {"annotation_rows": len(rows), "rated_rows": len(ratings), "reviewers": reviewers,
            "rubric_summary": summaries, "inter_rater_agreement": agreement,
            "notes": "Cohen kappa uses linear weights for ordinal 1–5 scores; interpret cautiously for small samples and incomplete overlap."}


def export_blinded(outputs_by_condition, annotation_path, key_path, seed=619):
    """Combine conditions, randomize anonymized row codes, and write a separate key."""
    entries = []
    for condition, outputs in outputs_by_condition:
        for row in outputs:
            entries.append({"condition": condition, "original_id": row["id"], "requirement": row["requirement"],
                            "generated_output": row.get("raw_output", ""), "reference_test": row.get("reference_test", "")})
    random.Random(seed).shuffle(entries)
    columns = ["item_id", "requirement", "generated_output", "reference_test", *RUBRIC, "reviewer_id", "comments"]
    apath, kpath = Path(annotation_path), Path(key_path)
    apath.parent.mkdir(parents=True, exist_ok=True); kpath.parent.mkdir(parents=True, exist_ok=True)
    with apath.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns); writer.writeheader()
        for i, row in enumerate(entries, 1):
            writer.writerow({"item_id": f"R{i:05d}", **{key: row[key] for key in ("requirement", "generated_output", "reference_test")}})
    with kpath.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["item_id", "condition", "original_id"]); writer.writeheader()
        for i, row in enumerate(entries, 1):
            writer.writerow({"item_id": f"R{i:05d}", "condition": row["condition"], "original_id": row["original_id"]})
    return len(entries)
