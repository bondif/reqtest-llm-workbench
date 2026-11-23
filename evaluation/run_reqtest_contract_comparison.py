"""Generate the API-contract-aware ReqTest prompt arm for APITestGenie examples."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from reqtest.generate import run_generation, save_outputs
from reqtest.llm import ChatCompletions
from reqtest.evaluation import score_outputs, write_report


ROOT = Path(__file__).resolve().parents[1]
CASES = {"petShop": "petstore", "catFact": "catfact"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", choices=tuple(CASES), required=True)
    parser.add_argument("--max-cost-usd", type=float, default=5)
    args = parser.parse_args()
    out = ROOT / "results" / f"apitestgenie-{CASES[args.api]}-matched"
    baseline = json.loads((out / "reqtest.jsonl").read_text(encoding="utf-8").splitlines()[0])
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    record = {"id": baseline["id"], "requirement": baseline["requirement"]}
    model = manifest["model"]
    client = ChatCompletions(model, max_cost_usd=args.max_cost_usd)
    rows = run_generation([record], client, language="typescript", strategy="contract", temperature=0)
    save_outputs(rows, out / "reqtest-contract.jsonl")
    scored, summary = score_outputs(rows)
    report = write_report(scored, summary, out / "reqtest-contract.evaluation.json", {
        "model": model, "provider": "Groq", "temperature": 0,
        "strategy": "contract", "api_spec_sha256": manifest["api_spec"]["sha256"],
        "requirement_id": baseline["id"],
    })
    raw = json.loads(rows[0]["raw_output"])
    (out / "reqtest-contract.test.ts").write_text(raw.get("generated_test_code", ""), encoding="utf-8")
    manifest["reqtest_contract"] = {
        "metrics": report["summary"], "usage": rows[0]["meta"].get("usage", {}),
        "latency_seconds": rows[0]["meta"].get("latency_seconds"),
        "code_extracted": bool(raw.get("generated_test_code", "").strip()),
        "max_cost_usd": args.max_cost_usd,
    }
    manifest["execution_status"] = "pending_contract_arm_runtime_evaluation"
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(out), "model": model, "summary": report["summary"],
                      "code_extracted": manifest["reqtest_contract"]["code_extracted"]}, indent=2))


if __name__ == "__main__":
    main()
