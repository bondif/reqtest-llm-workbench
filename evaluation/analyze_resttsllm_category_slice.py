#!/usr/bin/env python3
"""Summarize the frozen ReqTest/RestTSLLM CategoryService mutant comparison."""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "reqtest-resttsllm-category-slice-20261012"
RAW = RESULTS / "raw"
MODELS = ("claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral")
REFERENCE_TEST_COUNTS = {
    "claude": 32,
    "deepseek": 38,
    "gemini": 36,
    "gpt": 23,
    "maritaca": 16,
    "mixtral": 44,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def category_mutants(report_path: Path) -> dict[str, str]:
    report: dict[str, Any] = json.loads(report_path.read_text(encoding="utf-8"))
    matches = []
    for filename, item in report["files"].items():
        if not (filename.endswith("/CategoryService.cs") or filename.endswith("\\CategoryService.cs")):
            continue
        blocks = item if isinstance(item, list) else [item]
        matches.extend(block for block in blocks if block.get("mutants"))
    if len(matches) != 1:
        raise ValueError(f"Expected one mutated CategoryService source block in {report_path}; got {len(matches)}")
    statuses = {str(mutant["id"]): mutant["status"] for mutant in matches[0]["mutants"]}
    if len(statuses) != len(matches[0]["mutants"]):
        raise ValueError(f"Duplicate mutant ids in {report_path}")
    return statuses


def reference_counts(trx_path: Path) -> dict[str, int]:
    root = ET.parse(trx_path).getroot()
    summary = next(node for node in root.iter() if node.tag.rsplit("}", 1)[-1] == "Counters")
    return {key: int(summary.attrib[key]) for key in ("total", "passed", "failed", "notExecuted") if key in summary.attrib}


def summarize() -> dict[str, Any]:
    reqtest_status = category_mutants(RAW / "reqtest" / "mutation-report.json")
    model_statuses = {
        model: category_mutants(RAW / model / "mutation-report.json") for model in MODELS
    }
    all_ids = set(reqtest_status)
    if any(set(statuses) != all_ids for statuses in model_statuses.values()):
        raise ValueError("Comparator reports do not share the same CategoryService mutant IDs")

    ignored = {mutant_id for mutant_id, status in reqtest_status.items() if status == "Ignored"}
    eligible_ids = all_ids - ignored
    if len(eligible_ids) != 20 or len(ignored) != 12:
        raise ValueError(f"Unexpected mutation set: {len(eligible_ids)} eligible, {len(ignored)} ignored")
    for model, expected_passed in REFERENCE_TEST_COUNTS.items():
        counts = reference_counts(RAW / model / "reference.trx")
        if counts.get("passed") != expected_passed or counts.get("failed") != 0:
            raise ValueError(f"{model} reference TRX disagrees with expected valid-suite counts: {counts}")

    workspace_reproductions: dict[str, Any] = {}
    for condition in ("reqtest", "gpt"):
        original_path = RAW / condition / "mutation-report.json"
        rerun_path = RAW / condition / "workspace-reproduction-mutation-report.json"
        trx_path = RAW / condition / "workspace-reproduction-reference.trx"
        if rerun_path.exists() and trx_path.exists():
            rerun_status = category_mutants(rerun_path)
            if rerun_status != (reqtest_status if condition == "reqtest" else model_statuses["gpt"]):
                raise ValueError(f"Workspace rerun changed the mutant status vector for {condition}")
            workspace_reproductions[condition] = {
                "mutant_status_vector_identical": True,
                "reference_test_counts": reference_counts(trx_path),
                "mutation_report_sha256": sha256(rerun_path),
            }

    conditions: dict[str, Any] = {}
    reqtest_kills = {mutant_id for mutant_id in eligible_ids if reqtest_status[mutant_id] == "Killed"}
    conditions["ReqTest"] = {
        "kind": "generated Python integration test",
        "n_reference_tests": 1,
        "reference_valid": True,
        "killed": len(reqtest_kills),
        "survived": sum(reqtest_status[mid] == "Survived" for mid in eligible_ids),
        "no_coverage": sum(reqtest_status[mid] == "NoCoverage" for mid in eligible_ids),
        "denominator": len(eligible_ids),
        "mutation_score_percent": 100 * len(reqtest_kills) / len(eligible_ids),
    }

    pairwise: dict[str, Any] = {}
    for model, statuses in model_statuses.items():
        kills = {mutant_id for mutant_id in eligible_ids if statuses[mutant_id] == "Killed"}
        conditions[model] = {
            "kind": "published RestTSLLM xUnit integration suite",
            "n_reference_tests": REFERENCE_TEST_COUNTS[model],
            "reference_valid": True,
            "killed": len(kills),
            "survived": sum(statuses[mid] == "Survived" for mid in eligible_ids),
            "no_coverage": sum(statuses[mid] == "NoCoverage" for mid in eligible_ids),
            "denominator": len(eligible_ids),
            "mutation_score_percent": 100 * len(kills) / len(eligible_ids),
        }
        pairwise[model] = {
            "difference_percentage_points": 100 * (len(reqtest_kills) - len(kills)) / len(eligible_ids),
            "shared_kills": len(reqtest_kills & kills),
            "ReqTest_only_kills": sorted(reqtest_kills - kills, key=int),
            "RestTSLLM_only_kills": sorted(kills - reqtest_kills, key=int),
        }

    result = {
        "title": "ReqTest versus published RestTSLLM suites on one CategoryService slice",
        "created_utc_date": "2026-10-12",
        "analysis_status": "post-hoc exploratory extension of the original DeepSeek-only protocol",
        "api_source_manifest_sha256": sha256(RESULTS / "source-sha256.txt"),
        "reference_gate_matrix": {
            model: {
                **reference_counts(RAW / model / "reference.trx"),
                "reference_valid": reference_counts(RAW / model / "reference.trx").get("total", 0) > 0
                and reference_counts(RAW / model / "reference.trx").get("failed", 0) == 0,
            }
            for model in ("claude", "deepseek", "gemini", "gpt", "llama", "maritaca", "mixtral", "qwen", "original")
        },
        "mutant_catalog": {
            "eligible_mutants": len(eligible_ids),
            "excluded_block_overlap_mutants": len(ignored),
            "eligible_mutant_ids": sorted(eligible_ids, key=int),
        },
        "conditions": conditions,
        "paired_comparisons": pairwise,
        "workspace_reproductions": workspace_reproductions,
        "interpretation": {
            "supports": "A higher descriptive mutation score for this single ReqTest-generated category suite than each reference-valid published model suite on this pinned API slice.",
            "does_not_support": [
                "general superiority across APIs, requirements, models, or testing outcomes",
                "statistical generalization from one generated ReqTest suite and 20 fixed mutants",
                "algorithmic or field-wide originality",
            ],
        },
        "raw_reports_sha256": {
            "reqtest": sha256(RAW / "reqtest" / "mutation-report.json"),
            **{model: sha256(RAW / model / "mutation-report.json") for model in MODELS},
        },
    }
    replication_path = RESULTS / "replicates" / "temperature-0.2" / "analysis.json"
    if replication_path.exists():
        result["temperature_sampling_replication"] = json.loads(replication_path.read_text(encoding="utf-8"))
    return result


def main() -> None:
    summary = summarize()
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
