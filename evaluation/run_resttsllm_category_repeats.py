#!/usr/bin/env python3
"""Generate the frozen, exploratory temperature-sampling ReqTest replicates."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any

from reqtest.restestbench import ReqTestTool


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "reqtest-resttsllm-category-slice-20261012"
REPLICATES = RESULTS / "replicates" / "temperature-0.2"
SPEC = RESULTS / "raw" / "reqtest" / "openapi.json"
REQUIREMENT = (
    "For the Categories API: creating a category with a non-empty name of at most 30 characters succeeds and returns "
    "its positive identifier and exact name. Empty names and names longer than 30 characters are rejected with 400. "
    "A category created through POST can be retrieved through GET, updated through PUT using its created identifier, "
    "and deleted through DELETE; the updated name is returned and the deleted category is absent from the list. "
    "Use unique test data and do not assume any identifier exists."
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def prepare_environment() -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is not set; no inference was attempted")
    os.environ["REQTEST_MODEL"] = "openai/gpt-oss-20b"
    os.environ["REQTEST_STRATEGY"] = "contract"
    os.environ["REQTEST_TEMPERATURE"] = "0.2"
    os.environ["REQTEST_MAX_COST_USD"] = "4.10"
    os.environ["REQTEST_MAX_COMPLETION_TOKENS"] = "4096"
    os.environ["REQTEST_USE_RUNTIME_OPENAPI"] = "0"
    os.environ["REQTEST_PROJECT_COST_LIMIT_USD"] = "20"
    os.environ["REQTEST_BUDGET_LEDGER"] = str(ROOT / "results" / "groq-budget-ledger-20b.json")
    os.environ["REQTEST_TOTAL_BUDGET_LEDGER"] = str(ROOT / "results" / "groq-budget-total.json")


def generate_one(index: int) -> dict[str, Any]:
    run = REPLICATES / f"run-{index:02d}"
    run.mkdir(parents=True, exist_ok=False)
    test_path = run / "test_reqtest_contract_categories.py"
    outputs = run / "inference_outputs"
    outputs.mkdir()

    tool = ReqTestTool()
    client = tool._get_client()
    if client.pending_project_reservations_usd or client.pending_model_reservations_usd:
        raise RuntimeError("Pending Groq reservation exists; reconcile it before starting this replication")
    if client.project_spent_usd >= client.project_budget_limit_usd or client.spent_usd >= client.max_cost_usd:
        raise RuntimeError("The existing project or model spend cap has no remaining headroom")
    before_spend = client.spent_usd
    original_generate = client.generate
    call_hashes: list[str] = []

    def capture(prompt: str, *args: Any, **kwargs: Any):
        response, usage = original_generate(prompt, *args, **kwargs)
        output_path = outputs / f"response-{len(call_hashes) + 1:02d}.txt"
        output_path.write_text(response, encoding="utf-8")
        call_hashes.append(sha256(response.encode("utf-8")))
        return response, usage

    client.generate = capture  # type: ignore[method-assign]
    status = "generated"
    error: dict[str, str] | None = None
    try:
        actual_cost = tool.generate_test(
            REQUIREMENT,
            str(test_path),
            str(run),
            str(SPEC),
            "",
            service_base_url="http://127.0.0.1:5277",
        )
    except Exception as exc:  # Preserve failures; never repair after execution.
        actual_cost = round(client.spent_usd - before_spend, 10)
        status = "invalid_generation"
        error = {"type": type(exc).__name__, "message": str(exc)[:1200]}

    contract_path = test_path.with_suffix(".contract.json")
    audit = json.loads(contract_path.read_text(encoding="utf-8")) if contract_path.exists() else None
    metadata = {
        "status": status,
        "error": error,
        "replicate": index,
        "provider": "Groq",
        "model": "openai/gpt-oss-20b",
        "strategy": "contract",
        "temperature": 0.2,
        "rag": False,
        "chain_of_thought": False,
        "runtime_openapi": False,
        "max_completion_tokens": 4096,
        "model_ledger_cap_usd": 4.10,
        "project_ledger_cap_usd": 20.0,
        "actual_cost_usd": actual_cost,
        "inference_calls": len(call_hashes),
        "response_sha256": call_hashes,
        "requirement_sha256": sha256(REQUIREMENT.encode("utf-8")),
        "spec_sha256": sha256(SPEC.read_bytes()),
        "test_sha256": sha256(test_path.read_bytes()) if test_path.exists() else None,
        "contract_audit": audit,
    }
    (run / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if error and ("Cost cap would be exceeded" in error["message"]
                  or "Project-wide Groq budget would be exceeded" in error["message"]):
        raise RuntimeError("Groq's existing budget guard refused the request; stop without raising either cap")
    return metadata


def main() -> int:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    if count != 5:
        raise SystemExit("The frozen replication protocol requires exactly five runs")
    prepare_environment()
    if not SPEC.is_file():
        raise SystemExit(f"Missing frozen OpenAPI input: {SPEC}")
    REPLICATES.mkdir(parents=True, exist_ok=True)
    results = []
    for index in range(1, count + 1):
        metadata = generate_one(index)
        results.append(metadata)
        print(json.dumps({key: metadata[key] for key in (
            "replicate", "status", "actual_cost_usd", "inference_calls", "test_sha256"
        )}))
    print(json.dumps({
        "replicates": len(results),
        "generated": sum(item["status"] == "generated" for item in results),
        "charged_usd": round(sum(float(item["actual_cost_usd"]) for item in results), 10),
        "project_ledger": os.environ["REQTEST_TOTAL_BUDGET_LEDGER"],
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
