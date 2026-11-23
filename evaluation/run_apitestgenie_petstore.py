"""Matched-model single-case comparison with APITestGenie's public PetStore example.

Reads APITestGenie's prompt template as data from the pinned checkout, sends no
requests to its Python package, and records one Groq inference per approach.
The returned code must be reviewed before execution.
"""
from __future__ import annotations

import ast
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request

from reqtest.data import normalize_record
from reqtest.evaluation import score_outputs, write_report
from reqtest.generate import run_generation, save_outputs
from reqtest.llm import ChatCompletions


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "integrations" / "apitestgenie"
PROMPT_SOURCE = PACKAGE / "src" / "generate.py"
CASES = {
    "petShop": {
        "story": "pet_shop.txt",
        "api_url": "https://petstore.swagger.io/v2/swagger.json",
        "api_name": "petstore",
    },
    "catFact": {
        "story": "cat_fact.txt",
        "api_url": "https://catfact.ninja/docs?api-docs.json",
        "mirror_url": "https://raw.githubusercontent.com/api-evangelist/cat-facts-catfact/main/openapi/cat-facts-catfact-facts-api-openapi.yml",
        "api_name": "catfact",
    },
}
MODEL = "openai/gpt-oss-20b"


def _public_prompt_templates() -> tuple[str, str, str]:
    """Read APITestGenie's template constants without importing its dependencies."""
    module = ast.parse(PROMPT_SOURCE.read_text(encoding="utf-8"))
    cls = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == "Generate")
    values = {}
    for node in cls.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in {"test_example", "default_system_prompt", "default_user_prompt"}:
                values[node.targets[0].id] = ast.literal_eval(node.value)
    return values["test_example"], values["default_system_prompt"], values["default_user_prompt"]


def _fetch_openapi(api_case: dict) -> tuple[str, dict]:
    source_url = api_case["api_url"]
    official_status = None
    try:
        request = urllib.request.Request(source_url, headers={"User-Agent": "ReqTest-research-evaluation/0.1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            media_type = response.headers.get("content-type")
            status = response.status
    except urllib.error.HTTPError as exc:
        official_status = exc.code
        if not api_case.get("mirror_url"):
            raise
        source_url = api_case["mirror_url"]
        request = urllib.request.Request(source_url, headers={"User-Agent": "ReqTest-research-evaluation/0.1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            media_type = response.headers.get("content-type")
            status = response.status
    payload = json.loads(body) if source_url.endswith(".json") else body.decode("utf-8")
    spec_text = str(payload)
    metadata = {"requested_url": api_case["api_url"], "source_url": source_url,
                "official_endpoint_status": official_status or status, "http_status": status,
                "content_type": media_type, "sha256": hashlib.sha256(body).hexdigest(),
                "bytes": len(body), "spec_format": "json-object-string" if isinstance(payload, dict) else "yaml-text"}
    return spec_text, metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", choices=tuple(CASES), required=True)
    args = parser.parse_args()
    case = CASES[args.api]
    story_path = PACKAGE / "user_stories" / case["story"]
    out = ROOT / "results" / f"apitestgenie-{case['api_name']}-matched"
    out.mkdir(parents=True, exist_ok=True)
    story = story_path.read_text(encoding="utf-8").strip()
    api_spec, api_metadata = _fetch_openapi(case)
    model = os.getenv("REQTEST_MODEL", MODEL)
    cap = float(os.getenv("REQTEST_MAX_COST_USD", "5"))
    client = ChatCompletions(model, max_cost_usd=cap)

    example, system_template, user_template = _public_prompt_templates()
    content = {"user_story": story, "api_specification": str(api_spec), "test_example": example}
    system_prompt = system_template.format(**content)
    genie_prompt = user_template.format(**content)
    genie_raw, genie_meta = client.generate(genie_prompt, temperature=0, system_prompt=system_prompt)
    (out / "apitestgenie.meta.json").write_text(json.dumps(genie_meta, indent=2), encoding="utf-8")
    genie_match = re.search(r"TEST\s*:\s*```(?:typescript|ts|javascript|js)?\s*([\s\S]*?)```", genie_raw, re.I)
    genie_code = genie_match.group(1).strip() if genie_match else ""
    (out / "apitestgenie.raw.txt").write_text(genie_raw, encoding="utf-8")
    (out / "apitestgenie.test.ts").write_text(genie_code, encoding="utf-8")
    (out / "apitestgenie.prompt.sha256").write_text(
        hashlib.sha256((system_prompt + "\0" + genie_prompt).encode()).hexdigest() + "\n", encoding="ascii")

    combined_requirement = (
        story + "\n\nAPI specification supplied by APITestGenie example (Swagger/OpenAPI):\n" + api_spec
    )
    record = normalize_record({"id": f"apitestgenie-{case['api_name']}-example", "requirement": combined_requirement})
    reqtest_rows = run_generation([record], client, language="typescript", strategy="traceable", temperature=0)
    save_outputs(reqtest_rows, out / "reqtest.jsonl")
    reqtest_scored, reqtest_summary = score_outputs(reqtest_rows)
    reqtest_report = write_report(reqtest_scored, reqtest_summary, out / "reqtest.evaluation.json", {
        "model": model, "provider": "Groq", "temperature": 0,
        "strategy": "traceable", "api_spec_sha256": api_metadata["sha256"],
        "requirement_id": record["id"],
    })
    parsed = json.loads(reqtest_rows[0]["raw_output"])
    reqtest_code = parsed.get("generated_test_code", "")
    (out / "reqtest.test.ts").write_text(reqtest_code, encoding="utf-8")

    (out / "manifest.json").write_text(json.dumps({
        "comparison": f"APITestGenie public {case['api_name']} example vs ReqTest traceable",
        "scope": "one public business requirement; exploratory direct matched-model replication",
        "model": model, "provider": "Groq", "temperature": 0, "max_cost_usd": cap,
        "api_spec": api_metadata,
        "case_name": args.api,
        "story_path": str(story_path.relative_to(ROOT)),
        "story_sha256": hashlib.sha256(story.encode()).hexdigest(),
        "apitestgenie_prompt_source": str(PROMPT_SOURCE.relative_to(ROOT)),
        "apitestgenie_prompt_source_license": "GPL-3.0-or-later",
        "apitestgenie_prompt_sha256": hashlib.sha256((system_prompt + "\0" + genie_prompt).encode()).hexdigest(),
        "apitestgenie": {"usage": genie_meta.get("usage", {}),
                         "latency_seconds": genie_meta.get("latency_seconds"),
                         "code_extracted": bool(genie_code)},
        "reqtest": {"metrics": reqtest_report["summary"],
                    "usage": reqtest_rows[0]["meta"].get("usage", {}),
                    "latency_seconds": reqtest_rows[0]["meta"].get("latency_seconds"),
                    "valid_json": bool(reqtest_report["items"][0]["metrics"]["valid_json"]),
                    "code_extracted": bool(reqtest_code.strip())},
        "execution_status": "not_run_review_generated_code_before_execution",
        "note": "A single example cannot support a superiority claim. The returned test code is treated as untrusted input.",
    }, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(out), "model": model, "cost_cap_usd": cap,
                      "reqtest_summary": reqtest_report["summary"],
                      "apitestgenie_code_extracted": bool(genie_code),
                      "reqtest_code_extracted": bool(reqtest_code.strip())}, indent=2))


if __name__ == "__main__":
    main()
