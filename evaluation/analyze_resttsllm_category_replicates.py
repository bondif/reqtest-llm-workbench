#!/usr/bin/env python3
"""Analyze the five frozen temperature-sampling replicates without inference."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import statistics
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "reqtest-resttsllm-category-slice-20261012"
REPLICATES = RESULTS / "replicates" / "temperature-0.2"
BASELINES = RESULTS / "summary.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mutation_status(report_path: Path) -> dict[str, str]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    for name, entry in report["files"].items():
        if not (name.endswith("/CategoryService.cs") or name.endswith("\\CategoryService.cs")):
            continue
        blocks = entry if isinstance(entry, list) else [entry]
        for block in blocks:
            if block.get("mutants"):
                return {str(item["id"]): item["status"] for item in block["mutants"]}
    raise ValueError(f"No CategoryService mutants in {report_path}")


def trx_counts(path: Path) -> dict[str, int]:
    root = ET.parse(path).getroot()
    counters = next(node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "Counters")
    return {key: int(counters.attrib[key]) for key in ("total", "passed", "failed")}


def main() -> None:
    outcomes = []
    status_vectors = []
    for index in range(1, 6):
        run = REPLICATES / f"run-{index:02d}"
        metadata = json.loads((run / "metadata.json").read_text(encoding="utf-8"))
        report_path = run / "mutation-report.json"
        trx_path = run / "reference.trx"
        vectors = mutation_status(report_path)
        counts = trx_counts(trx_path)
        if counts != {"total": 1, "passed": 1, "failed": 0}:
            raise ValueError(f"Replicate {index} failed its reference gate: {counts}")
        if len(vectors) != 32 or sum(value != "Ignored" for value in vectors.values()) != 20:
            raise ValueError(f"Replicate {index} has a different mutant universe")
        if metadata["status"] != "generated" or metadata["contract_audit"]["remaining_findings"]:
            raise ValueError(f"Replicate {index} generation/static audit is not valid")
        responses = list((run / "inference_outputs").glob("response-*.txt"))
        if len(responses) != metadata["inference_calls"]:
            raise ValueError(f"Replicate {index} has a response count mismatch")
        killed = sorted((key for key, status in vectors.items() if status == "Killed"), key=int)
        survived = sorted((key for key, status in vectors.items() if status == "Survived"), key=int)
        uncovered = sorted((key for key, status in vectors.items() if status == "NoCoverage"), key=int)
        if len(killed) + len(survived) + len(uncovered) != 20:
            raise ValueError(f"Replicate {index} status counts do not sum to 20")
        if metadata.get("mutation"):
            for key, expected in (("killed_mutant_ids", killed), ("survived_mutant_ids", survived),
                                  ("uncovered_mutant_ids", uncovered)):
                if metadata["mutation"].get(key) is not None and metadata["mutation"][key] != expected:
                    raise ValueError(f"Replicate {index} saved {key} disagree with its Stryker JSON")
        status_vectors.append(vectors)
        outcomes.append({
            "replicate": index,
            "test_sha256": metadata["test_sha256"],
            "distinct_test_source": True,
            "inference_calls": metadata["inference_calls"],
            "static_repairs": metadata["contract_audit"]["repair_attempts"],
            "reference_gate": counts,
            "mutation": {
                "killed": len(killed),
                "survived": len(survived),
                "no_coverage": len(uncovered),
                "denominator": 20,
                "score_percent": 100 * len(killed) / 20,
                "killed_mutant_ids": killed,
                "survived_mutant_ids": survived,
                "uncovered_mutant_ids": uncovered,
                "stryker_report_sha256": sha256(report_path),
            },
            "actual_cost_usd": metadata["actual_cost_usd"],
        })

    if len({item["test_sha256"] for item in outcomes}) != 5:
        raise ValueError("The five final test sources are not distinct")
    status_vector_identical = all(vector == status_vectors[0] for vector in status_vectors[1:])
    if not status_vector_identical:
        raise ValueError("Sampled suites differ in mutant status vectors")

    scores = [item["mutation"]["score_percent"] for item in outcomes]
    baseline_summary = json.loads(BASELINES.read_text(encoding="utf-8"))
    comparator_scores = {
        model: baseline_summary["conditions"][model]["mutation_score_percent"]
        for model in ("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")
    }
    total_ledger = json.loads((ROOT / "results" / "groq-budget-total.json").read_text(encoding="utf-8"))
    model_ledger = json.loads((ROOT / "results" / "groq-budget-ledger-20b.json").read_text(encoding="utf-8"))
    result = {
        "protocol": "evaluation/RESTTSLLM_CATEGORY_REPLICATION_PROTOCOL_2026-10-12.md",
        "provider": "Groq",
        "model": "openai/gpt-oss-20b",
        "temperature": 0.2,
        "strategy": "contract",
        "rag": False,
        "chain_of_thought": False,
        "requested_replicates": 5,
        "generation_valid": 5,
        "reference_valid": 5,
        "mutation_scored": 5,
        "distinct_test_sources": 5,
        "mutant_status_vector_identical_across_replicates": status_vector_identical,
        "scores_percent": scores,
        "median_score_percent": statistics.median(scores),
        "range_percent": [min(scores), max(scores)],
        "pairwise_difference_percentage_points_vs_published_suites": {
            model: [score - baseline for score in scores]
            for model, baseline in comparator_scores.items()
        },
        "inference_calls_total": sum(item["inference_calls"] for item in outcomes),
        "static_repairs_total": sum(item["static_repairs"] for item in outcomes),
        "actual_cost_usd": round(sum(float(item["actual_cost_usd"]) for item in outcomes), 10),
        "project_ledger_after_inference": {
            "spent_usd": total_ledger["total_cost_usd"],
            "cap_usd": total_ledger["budget_limit_usd"],
            "remaining_usd": round(total_ledger["budget_limit_usd"] - total_ledger["total_cost_usd"], 10),
            "pending_reservations": len(total_ledger.get("pending_reservations", [])),
        },
        "gpt_oss_20b_model_ledger_after_inference": {
            "spent_usd": model_ledger["total_cost_usd"],
            "cap_usd": 4.10,
            "remaining_usd": round(4.10 - model_ledger["total_cost_usd"], 10),
        },
        "outcomes": outcomes,
        "interpretation": "This repeated direction supports score stability over five sampled outputs on this single API slice. It does not support broad test-quality superiority, causal method effects, or algorithmic originality.",
    }
    (REPLICATES / "analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
