#!/usr/bin/env python3
"""Generate five frozen ProductService comparison samples using Groq inference."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any

from reqtest.restestbench import ReqTestTool


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "reqtest-resttsllm-product-slice-20261012"
REPLICATES = RESULTS / "replicates" / "temperature-0.2"
SPEC = ROOT / "results" / "reqtest-resttsllm-category-slice-20261012" / "raw" / "reqtest" / "openapi.json"
REQUIREMENT = (
    "Create a category using a unique non-empty name no longer than 30 characters. Create a product with a unique "
    "non-empty name of at most 50 characters, a quantity in the documented range 0–100, unit Gram, and the created "
    "category ID. Verify the successful response contains a positive product ID and the requested name, quantity, "
    "and unit. Verify the category-filtered products list contains the created product. Update the product by its ID "
    "and verify the returned changed name and quantity. Delete it and verify the delete response and that it no longer "
    "appears in the category-filtered list. Verify a 51-character product name, quantity 101, and an unknown category "
    "ID each produce HTTP 400. Use unique values and do not assume an existing category or product ID."
)


def digest(data: bytes) -> str:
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
    test_path = run / "test_reqtest_contract_products.py"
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
    response_hashes: list[str] = []

    def capture(prompt: str, *args: Any, **kwargs: Any):
        response, usage = original_generate(prompt, *args, **kwargs)
        (outputs / f"response-{len(response_hashes) + 1:02d}.txt").write_text(response, encoding="utf-8")
        response_hashes.append(digest(response.encode("utf-8")))
        return response, usage

    client.generate = capture  # type: ignore[method-assign]
    status = "generated"
    error: dict[str, str] | None = None
    try:
        tool.generate_test(
            REQUIREMENT, str(test_path), str(run), str(SPEC), "",
            service_base_url="http://127.0.0.1:5277",
        )
    except Exception as exc:
        status = "invalid_generation"
        error = {"type": type(exc).__name__, "message": str(exc)[:1200]}
    actual_cost = round(client.spent_usd - before_spend, 10)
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
        "inference_calls": len(response_hashes),
        "response_sha256": response_hashes,
        "requirement_sha256": digest(REQUIREMENT.encode("utf-8")),
        "spec_sha256": digest(SPEC.read_bytes()),
        "test_sha256": digest(test_path.read_bytes()) if test_path.exists() else None,
        "contract_audit": audit,
    }
    (run / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    if error and ("Cost cap would be exceeded" in error["message"]
                  or "Project-wide Groq budget would be exceeded" in error["message"]):
        raise RuntimeError("Groq's existing budget guard refused the request; stop without raising either cap")
    return metadata


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    if count != 5:
        raise SystemExit("The frozen replication protocol requires exactly five runs")
    prepare_environment()
    if not SPEC.is_file():
        raise SystemExit(f"Missing frozen OpenAPI input: {SPEC}")
    REPLICATES.mkdir(parents=True, exist_ok=True)
    outcomes = []
    for index in range(1, 6):
        item = generate_one(index)
        outcomes.append(item)
        print(json.dumps({key: item[key] for key in (
            "replicate", "status", "actual_cost_usd", "inference_calls", "test_sha256"
        )}))
    print(json.dumps({
        "requested_replicates": 5,
        "generated": sum(item["status"] == "generated" for item in outcomes),
        "charged_usd": round(sum(float(item["actual_cost_usd"]) for item in outcomes), 10),
        "project_ledger": os.environ["REQTEST_TOTAL_BUDGET_LEDGER"],
    }))


if __name__ == "__main__":
    main()
