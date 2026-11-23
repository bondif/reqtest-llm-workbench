"""One bounded LLM repair pass for static OpenAPI-lint findings on public examples."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from reqtest.api_contract import lint_generated_test
from reqtest.evaluation import score_outputs, write_report
from reqtest.generate import run_generation, save_outputs
from reqtest.llm import ChatCompletions


ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "petShop": {
        "slug": "petstore", "base_url": "https://petstore.swagger.io/v2",
        "runtime_note": "The matched public-demo baseline's POST succeeded anonymously; no credential was supplied to either generator.",
    },
    "catFact": {
        "slug": "catfact", "base_url": "https://catfact.ninja",
        "runtime_note": "The fetched OpenAPI document omitted a server URL; the evaluation runner supplies this verified service base URL.",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", choices=tuple(CASES), required=True)
    parser.add_argument("--max-cost-usd", type=float, default=5)
    args = parser.parse_args()
    case = CASES[args.api]
    out = ROOT / "results" / f"apitestgenie-{case['slug']}-matched"
    original = json.loads((out / "reqtest.jsonl").read_text(encoding="utf-8").splitlines()[0])
    first = json.loads((out / "reqtest-contract.jsonl").read_text(encoding="utf-8").splitlines()[0])
    first_code = json.loads(first["raw_output"]).get("generated_test_code", "")
    findings = lint_generated_test(original["requirement"], first_code,
                                   expected_api_base_url=case["base_url"])
    save_outputs([first], out / "reqtest-contract-attempt1.jsonl")
    (out / "reqtest-contract-attempt1.test.ts").write_text(first_code, encoding="utf-8")

    final = first
    repair_used = False
    if findings:
        repair_used = True
        note = "\n\nSTATIC CONTRACT CHECK FEEDBACK (one repair attempt):\n"
        note += "\n".join(f"- {issue}" for issue in findings)
        note += f"\n- Use this API base URL in executable calls: {case['base_url']}"
        note += f"\n- Runtime context: {case['runtime_note']}"
        note += (
            "\nCorrect the generated TypeScript/Jest source and return the full required JSON object. "
            "Do not create a test that fails only because an unavailable credential is missing. "
            "Keep the test limited to the stated business behavior."
        )
        repair_record = {"id": original["id"], "requirement": original["requirement"] + note}
        client = ChatCompletions(first["meta"].get("model", "openai/gpt-oss-20b"), max_cost_usd=args.max_cost_usd)
        rows = run_generation([repair_record], client, language="typescript", strategy="contract", temperature=0)
        final = rows[0]
        final["requirement"] = original["requirement"]
        final["meta"]["repair_attempts"] = 1
        final["meta"]["repair_feedback"] = findings
        final_code = json.loads(final["raw_output"]).get("generated_test_code", "")
    else:
        final_code = first_code
        final["meta"]["repair_attempts"] = 0

    remaining = lint_generated_test(original["requirement"], final_code,
                                    expected_api_base_url=case["base_url"])
    final["meta"]["contract_lint_issues"] = remaining
    save_outputs([final], out / "reqtest-contract-repaired.jsonl")
    (out / "reqtest-contract-repaired.test.ts").write_text(final_code, encoding="utf-8")
    scored, summary = score_outputs([final])
    report = write_report(scored, summary, out / "reqtest-contract-repaired.evaluation.json", {
        "model": first["meta"].get("model", "openai/gpt-oss-20b"), "provider": "Groq",
        "strategy": "contract with one static-lint feedback retry", "temperature": 0,
        "api_spec_sha256": json.loads((out / "manifest.json").read_text(encoding="utf-8"))["api_spec"]["sha256"],
        "requirement_id": original["id"], "repair_attempts": int(repair_used),
        "initial_lint_findings": findings, "remaining_lint_findings": remaining,
    })
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["reqtest_contract_repair"] = {
        "repair_attempts": int(repair_used), "initial_lint_findings": findings,
        "remaining_lint_findings": remaining, "summary": report["summary"],
        "execution_status": "not_run_after_repair",
        "outputs": "reqtest-contract-repaired.jsonl",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(out), "repair_attempts": int(repair_used),
                      "initial_findings": findings, "remaining_findings": remaining,
                      "summary": report["summary"]}, indent=2))


if __name__ == "__main__":
    main()
