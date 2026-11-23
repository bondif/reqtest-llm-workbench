"""Create an auditable RESTestBench report for cached vs live OpenAPI context."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "data" / "cache" / "RESTestBench" / "results"
RUNS = {
    "historical_cached_contract": "reqtest_adapter_20261010_100407",
    "current_cached_contract": "reqtest_adapter_20261010_140136",
    "current_live_contract": "reqtest_adapter_20261010_143107",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(run_id: str) -> dict:
    base = BENCH / run_id / "fastapi"
    evaluation = json.loads((base / "evaluation_results.json").read_text(encoding="utf-8"))
    execution = json.loads((base / "execution_results.json").read_text(encoding="utf-8"))
    manifest = json.loads((base / "generation_manifest.json").read_text(encoding="utf-8"))
    requirements = []
    for row in evaluation["requirements"]:
        requirement_id = row["requirement_id"]
        source = base / "generated_tests" / f"req_{requirement_id}" / "test_api.py"
        audit_path = source.with_suffix(".contract.json")
        audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
        expected = row.get("valid_test", {})
        requirements.append({
            "requirement_id": requirement_id,
            "valid_service_pass": bool(expected.get("passes_on_valid")),
            "mutants_killed": len(expected.get("mutants_killed", [])),
            "mutants_total": int(expected.get("max_score", 0)),
            "mutant_ids_killed": expected.get("mutants_killed", []),
            "source_sha256": sha256(source) if source.exists() else None,
            "audit_sha256": sha256(audit_path) if audit_path.exists() else None,
            "spec_source": audit.get("retrieval", {}).get("spec_source"),
            "cached_spec_sha256": audit.get("retrieval", {}).get("cached_spec_sha256"),
            "runtime_spec_sha256": audit.get("retrieval", {}).get("runtime_spec_sha256"),
        })
    total_mutants = sum(item["mutants_total"] for item in requirements)
    kills = sum(item["mutants_killed"] for item in requirements)
    attempted = sum(
        row.get("execution_context") != "valid"
        for row in execution.get("results", [])
    )
    return {
        "run_id": run_id,
        "requirements": len(requirements),
        "valid_service_passes": sum(item["valid_service_pass"] for item in requirements),
        "mutants_killed": kills,
        "mutants_total": total_mutants,
        "mutants_attempted": attempted,
        "mutants_skipped": max(0, total_mutants - attempted),
        "generation_cost_usd": round(sum(
            float(row.get("generation_cost") or 0.0) for row in manifest.get("tests", [])
        ), 10),
        "per_requirement": requirements,
    }


def main() -> None:
    runs = {name: summarize(run_id) for name, run_id in RUNS.items()}
    report = {
        "benchmark": "RESTestBench FastAPI requirements 1-5",
        "dataset": "Public RESTestBench; cached spec and running FastAPI service",
        "model": "openai/gpt-oss-20b via Groq",
        "temperature": 0,
        "timeout_seconds": 180,
        "arms": runs,
        "matched_current_cached_vs_live": {
            "same_model_prompt_and_linter": True,
            "only_configured_difference": "REQTEST_USE_RUNTIME_OPENAPI=0 vs 1",
            "valid_service_pass_difference": runs["current_live_contract"]["valid_service_passes"]
                - runs["current_cached_contract"]["valid_service_passes"],
            "mutant_kill_difference": runs["current_live_contract"]["mutants_killed"]
                - runs["current_cached_contract"]["mutants_killed"],
            "interpretation": "No observed score advantage for live OpenAPI on this five-requirement sample; live context provides runtime contract provenance and reflects schema differences.",
        },
        "limitations": [
            "Five requirements from one service; exploratory, not a powered general comparison.",
            "One inference generation per requirement per arm; temperature zero does not remove provider nondeterminism.",
            "RESTestBench's listed mutant set is finite and incomplete as a correctness oracle.",
            "An earlier cached-contract run scored higher; results do not establish superiority over prior work.",
        ],
    }
    target = ROOT / "results" / "restestbench-runtime-openapi-ablation.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
