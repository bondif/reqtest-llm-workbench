"""One-shot, mutant-blind Qwen repair for the frozen exploratory follow-up."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/raitg-qwen38-sensitivity"
OUT = ROOT / "results/raitg-qwen38-repair-exploratory"
MODEL = "qwen/qwen3.8-27b"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no inference attempted")
    from reqtest.llm import ChatCompletions
    from reqtest.restestbench import ReqTestTool

    diagnostics = json.loads((OUT / "baseline-diagnostics.json").read_text(encoding="utf-8"))
    model_ledger = ROOT / "results/groq-budget-ledger-qwen38.json"
    project_ledger = ROOT / "results/groq-budget-total.json"
    cost_file = OUT / "generation-cost.json"
    if cost_file.exists():
        cost_audit = json.loads(cost_file.read_text(encoding="utf-8"))
        baseline_model = float(cost_audit["extension_start_model_usd"])
        baseline_project = float(cost_audit["extension_start_project_usd"])
    else:
        baseline_model = float(json.loads(model_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
        baseline_project = float(json.loads(project_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
        cost_file.write_text(json.dumps({"status": "in_progress", "provider": "Groq", "model": MODEL,
                                        "extension_start_model_usd": baseline_model,
                                        "extension_start_project_usd": baseline_project,
                                        "study_extension_cap_usd": 2.0,
                                        "project_hard_cap_usd": 20.0}, indent=2), encoding="utf-8")
    model_cap = baseline_model + 2.0
    os.environ.update({"REQTEST_BASE_URL": "https://api.groq.com/openai/v1",
                       "REQTEST_MODEL": MODEL,
                       "REQTEST_STRATEGY": "traceable",
                       "REQTEST_BUDGET_LEDGER": str(model_ledger),
                       "REQTEST_TOTAL_BUDGET_LEDGER": str(project_ledger),
                       "REQTEST_MAX_COST_USD": str(model_cap),
                       "REQTEST_PROJECT_COST_LIMIT_USD": "20",
                       "REQTEST_MAX_COMPLETION_TOKENS": "2048",
                       "REQTEST_USE_RUNTIME_OPENAPI": "0"})
    client = ChatCompletions(MODEL, max_cost_usd=model_cap, max_completion_tokens=2048)
    tool = ReqTestTool()
    tool.client = client
    for record in diagnostics:
        app, rid = record["app"], record["requirement_id"]
        original = BASE / "generated/reqtest_traceable" / app / f"{rid}.py"
        portfolio = OUT / "generated/reqtest_traceable" / app / f"{rid}.py"
        candidate = OUT / "candidates" / app / f"{rid}.py"
        audit_path = OUT / "audits" / app / f"{rid}.json"
        for target in (portfolio, candidate, audit_path):
            target.parent.mkdir(parents=True, exist_ok=True)
        if not portfolio.exists():
            portfolio.write_bytes(original.read_bytes())
        if audit_path.exists() and json.loads(audit_path.read_text(encoding="utf-8")).get("status") in {"complete", "error", "unchanged"}:
            continue
        audit = {"app": app, "requirement_id": rid, "model": MODEL, "provider": "Groq",
                 "original_sha256": sha(original), "temperature": 0, "max_completion_tokens": 2048,
                 "mutant_feedback_used": False}
        if record["previously_valid"] or record["generation_status"] != "complete" or record.get("repeat_passed"):
            audit.update({"status": "unchanged", "reason": "already valid, generation error, or unstable baseline"})
        else:
            try:
                result = tool.repair_test_after_valid_failure(
                    scenario_description=record["requirement"],
                    spec_path=str(BASE / "no-openapi-for-traceable.json"),
                    service_base_url="http://127.0.0.1:8000",
                    test_code=original.read_text(encoding="utf-8"),
                    failure_output=record["baseline_diagnostic"],
                )
                candidate.write_text(result["code"], encoding="utf-8")
                audit.update({"status": "complete", "candidate_sha256": sha(candidate),
                              "source_findings": result["source_findings"],
                              "candidate_rejected": bool(result["source_findings"]),
                              "prompt_sha256": result["prompt_sha256"],
                              "provider_usage": result.get("provider_usage", {}),
                              "cost_usd": result["cost_usd"]})
            except Exception as exc:
                audit.update({"status": "error", "error_type": type(exc).__name__,
                              "error": str(exc)[:1000]})
                audit_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
                print(f"{app} {rid}: error; stopping", flush=True)
                raise SystemExit("Repair inference stopped after an error; never retry an uncertain outcome implicitly.")
        audit_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
        print(f"{app} {rid}: {audit['status']} rejected={audit.get('candidate_rejected', False)}", flush=True)
    final_model = float(json.loads(model_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    final_project = float(json.loads(project_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    cost_file.write_text(json.dumps({"status": "generation_complete", "provider": "Groq", "model": MODEL,
                                    "extension_start_model_usd": baseline_model,
                                    "extension_end_model_usd": final_model,
                                    "extension_model_cost_usd": final_model - baseline_model,
                                    "study_extension_cap_usd": 2.0,
                                    "extension_start_project_usd": baseline_project,
                                    "extension_end_project_usd": final_project,
                                    "project_hard_cap_usd": 20.0}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
