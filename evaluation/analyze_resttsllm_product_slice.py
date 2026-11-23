#!/usr/bin/env python3
"""Summarize the frozen ReqTest ProductService replication and public baselines."""
from __future__ import annotations

import json
from pathlib import Path
import statistics
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results" / "reqtest-resttsllm-product-slice-20261012"
REPLICATES = RESULT / "replicates" / "temperature-0.2"
PROJECTS = ROOT / "data" / "cache" / "resttsllm" / "projects" / "supermarket-api"
MODELS = ["claude", "deepseek", "gemini", "gpt", "maritaca", "mixtral"]


def service_mutants(path: Path) -> list[dict]:
    report = json.loads(path.read_text(encoding="utf-8"))
    matches = [value["mutants"] for name, value in report["files"].items()
               if name.replace("\\", "/").endswith("/Services/ProductService.cs")]
    if len(matches) != 1:
        raise ValueError(f"Expected one ProductService entry in {path}, got {len(matches)}")
    return matches[0]


def summarize(mutants: list[dict]) -> dict:
    eligible = [m for m in mutants if m["status"] != "Ignored"]
    return {
        "target_mutants": len(mutants),
        "eligible": len(eligible),
        "killed": sum(m["status"] == "Killed" for m in eligible),
        "survived": sum(m["status"] == "Survived" for m in eligible),
        "no_coverage": sum(m["status"] == "NoCoverage" for m in eligible),
        "score": sum(m["status"] == "Killed" for m in eligible) / len(eligible),
        "mutant_status": {m["id"]: m["status"] for m in eligible},
        "killed_ids": sorted(m["id"] for m in eligible if m["status"] == "Killed"),
    }


def trx_passed(path: Path) -> bool:
    root = ET.parse(path).getroot()
    namespace = {"x": root.tag.split("}")[0].strip("{")} if "}" in root.tag else {}
    results = root.findall(".//x:UnitTestResult" if namespace else ".//UnitTestResult", namespace)
    return bool(results) and all(r.attrib.get("outcome") == "Passed" for r in results)


def main() -> None:
    rows = []
    for index in range(1, 6):
        run = REPLICATES / f"run-{index:02d}"
        trx = run / "stryker" / "reference.trx"
        if not trx.exists():
            trx = ROOT / "evaluation" / "reqtest-product-bridge" / "TestResults" / f"product-run-{index:02d}-reference.trx"
        passed = trx_passed(trx) if trx.exists() else False
        report = run / "stryker" / "mutation-report.json"
        meta = json.loads((run / "metadata.json").read_text(encoding="utf-8"))
        row = {"replicate": index, "generated": meta["status"] == "generated", "reference_pass": passed,
               "cost_usd": meta["actual_cost_usd"], "test_sha256": meta["test_sha256"]}
        if not passed:
            row["reference_failure"] = "Generated category name exceeded API's 30-character limit (UUID formatted without truncation)."
        if report.exists():
            row.update(summarize(service_mutants(report)))
        else:
            row["mutation_scored"] = False
        rows.append(row)

    baselines = {}
    for model in MODELS:
        test_dir = PROJECTS / f"supermarket-api-llm-{model}" / "IntegrationTests"
        outputs = sorted((test_dir / "StrykerOutput").glob("*/reports/mutation-report.json"))
        if not outputs:
            raise FileNotFoundError(f"Missing Stryker report for {model}")
        report = outputs[-1]
        summary = summarize(service_mutants(report))
        trx_candidates = sorted((test_dir / "TestResults").glob(f"{model}-product-reference.trx"))
        baselines[model] = {"reference_pass": trx_passed(trx_candidates[-1]), **summary,
                            "report": str(report.relative_to(ROOT))}

    scored = [r for r in rows if r.get("score") is not None and r["reference_pass"]]
    baseline_scores = {m: round(v["score"] * 100, 2) for m, v in baselines.items()}
    matching = all(r["mutant_status"] == scored[0]["mutant_status"] for r in scored[1:]) if scored else False
    output = {
        "title": "ReqTest versus RestTSLLM on ProductService mutation slice",
        "protocol": "post-hoc exploratory; single public Supermarket API; five planned ReqTest generations",
        "reqtest_replicates": rows,
        "reqtest_valid_count": len(scored),
        "reqtest_failed_reference_count": sum(not r["reference_pass"] for r in rows),
        "reqtest_score_percent": [round(r["score"] * 100, 2) for r in scored],
        "reqtest_median_score_percent": round(statistics.median(r["score"] for r in scored) * 100, 2) if scored else None,
        "reqtest_range_percent": [round(min(r["score"] for r in scored) * 100, 2), round(max(r["score"] for r in scored) * 100, 2)] if scored else None,
        "identical_status_vectors_across_valid_replicates": matching,
        "baseline_scores_percent": baseline_scores,
        "baseline_summaries": baselines,
        "reqtest_vs_baseline_point_differences": {m: [round(r["score"]*100-baseline_scores[m], 2) for r in scored] for m in MODELS},
        "total_groq_cost_usd": round(sum(r["cost_usd"] for r in rows), 10),
        "project_spend_after_inference_usd": json.loads((ROOT / "results" / "groq-budget-total.json").read_text(encoding="utf-8"))["total_cost_usd"],
        "project_cap_usd": 20.0,
        "interpretation": "Descriptive comparison only. The reference-failing generated sample is excluded from mutation scoring. Different prompts, requirement scopes and test languages prevent causal attribution; results do not establish field-wide superiority or originality.",
    }
    (REPLICATES / "analysis.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: output[k] for k in ("reqtest_valid_count", "reqtest_failed_reference_count", "reqtest_score_percent", "reqtest_median_score_percent", "baseline_scores_percent", "reqtest_vs_baseline_point_differences", "total_groq_cost_usd")}, indent=2))


if __name__ == "__main__":
    main()
