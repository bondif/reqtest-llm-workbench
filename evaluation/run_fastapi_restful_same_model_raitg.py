"""Generate same-Groq-model RAITG v5 arms on FastAPI-restful requirements."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RAITG = ROOT / "data/cache/TestCaseGen_Research"
RESULT = ROOT / "results/fastapi-restful-confirmation"
MODEL = "openai/gpt-oss-20b"
ARMS = ("raitg_gptoss_reqonly", "raitg_gptoss_full")
EMPTY_RESPONSE_SHA256 = hashlib.sha256(b"").hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no API call was made")
    ledger = ROOT / "results/groq-budget-ledger-20b.json"
    project_ledger = ROOT / "results/groq-budget-total.json"
    previous_run = json.loads((RESULT / "same-model-generation-cost.json").read_text(encoding="utf-8"))
    initial_model_cost = float(previous_run["model_ledger_before_usd"])
    initial_project_cost = float(previous_run["project_ledger_before_usd"])
    before_cost = float(json.loads(ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    before_project = float(json.loads(project_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    model_cap = initial_model_cost + 1.0
    os.environ.update({
        "REQTEST_BASE_URL": "https://api.groq.com/openai/v1",
        "REQTEST_BUDGET_LEDGER": "results/groq-budget-ledger-20b.json",
        "REQTEST_TOTAL_BUDGET_LEDGER": "results/groq-budget-total.json",
        "REQTEST_PROJECT_COST_LIMIT_USD": "20",
    })
    from reqtest.llm import ChatCompletions
    client = ChatCompletions(MODEL, max_cost_usd=model_cap, max_completion_tokens=8000)

    scripts = RAITG / "scripts"
    sys.path.insert(0, str(scripts))
    import prompts, verify, json_extract  # type: ignore

    raw = json.loads((RAITG / "datasets/combined.json").read_text(encoding="utf-8"))
    requirements = [r for r in raw if r["target_app"] == "fastapi-restful"]
    (RESULT / "generated").mkdir(parents=True, exist_ok=True)
    for arm in ARMS:
        condition = arm.removeprefix("raitg_gptoss_")
        out = RESULT / "generated" / arm
        out.mkdir(parents=True, exist_ok=True)
        for req in requirements:
            source = out / f"{req['id']}.py"
            log = out / f"{req['id']}.json"
            if log.exists():
                old = json.loads(log.read_text(encoding="utf-8"))
                if (old.get("status") == "complete" and old.get("test_count", 0) >= 3
                        and old.get("raw_response_sha256") != EMPTY_RESPONSE_SHA256):
                    continue
            started = time.perf_counter()
            inference_calls = []
            audit = {"arm": arm, "requirement_id": req["id"], "model": MODEL, "provider": "Groq",
                     "temperature": 0, "max_completion_tokens": 8000, "status": "started"}
            def complete(prompt: str) -> str:
                text, meta = client.generate(prompt, temperature=0.0)
                usage = meta["usage"]
                inference_calls.append({"prompt_tokens": int(usage.get("prompt_tokens", 0)),
                                        "completion_tokens": int(usage.get("completion_tokens", 0)),
                                        "latency_seconds": meta["latency_seconds"],
                                        "estimated_cost_usd": meta["estimated_cost_usd"]})
                return text
            try:
                kwargs = {"mode": "full", "inject_source": condition == "full"}
                prompt = prompts.compose_prompt(req, target_framework="pytest", **kwargs)
                raw_response = complete(prompt)
                try:
                    doc = json_extract.extract_json(raw_response)
                    if not isinstance(doc, dict):
                        raise ValueError("RAITG output was not a JSON object")
                except Exception:
                    doc = {"requirement_id": req["id"], "reasoning": "unparsed", "tests": [],
                           "_raw_response": raw_response[:2000]}
                initial = verify.verify(doc, req["id"])
                accepted_repair = False
                if not initial.ok:
                    repaired_raw = complete(prompts.repair_prompt(req, json.dumps(doc), initial.violations))
                    try:
                        candidate = json_extract.extract_json(repaired_raw)
                        after = verify.verify(candidate, req["id"])
                        if isinstance(candidate, dict) and (after.ok or len(after.violations) <= len(initial.violations)):
                            doc = candidate
                            accepted_repair = True
                    except Exception:
                        pass
                tests = doc.get("tests", []) if isinstance(doc, dict) else []
                code = "\n\n".join(t.get("executable", "") for t in tests if isinstance(t, dict))
                source.write_text(code.strip() + "\n" if code.strip() else "# no executable generated test\n",
                                  encoding="utf-8")
                audit.update({"status": "complete", "verification_initial_ok": initial.ok,
                              "verification_initial_violations": initial.violations,
                              "repair_attempted": len(inference_calls) > 1, "repair_accepted": accepted_repair,
                              "test_count": len(tests), "raw_response_sha256": hashlib.sha256(
                                  raw_response.encode("utf-8")).hexdigest(),
                              "inference_calls": inference_calls, "generated_sha256": sha(source),
                              "elapsed_seconds": time.perf_counter() - started})
            except Exception as exc:
                source.write_text("# generation error\n", encoding="utf-8")
                audit.update({"status": "error", "error_type": type(exc).__name__,
                              "error": str(exc)[:1200], "inference_calls": inference_calls,
                              "elapsed_seconds": time.perf_counter() - started})
            log.write_text(json.dumps(audit, indent=2), encoding="utf-8")
            print(f"{arm} {req['id']} {audit['status']} calls={len(inference_calls)} "+
                  f"cost=${sum(c['estimated_cost_usd'] for c in inference_calls if c['estimated_cost_usd'] is not None):.5f}",
                  flush=True)
    after_model = float(json.loads(ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    after_project = float(json.loads(project_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    replacement_cost = sum(
        float(call.get("estimated_cost_usd") or 0.0)
        for arm in ARMS for log in (RESULT / "generated" / arm).glob("*.json")
        for audit in [json.loads(log.read_text(encoding="utf-8"))]
        if audit.get("max_completion_tokens") == 8000
        for call in audit.get("inference_calls", []))
    initial_attempt_cost = float(previous_run.get(
        "initial_2500_attempt_cost_usd", previous_run.get("extension_model_cost_usd", 0.0)))
    details = {
        "arms": list(ARMS), "model": MODEL, "provider": "Groq", "temperature": 0,
        "extension_model_cost_usd": initial_attempt_cost + replacement_cost,
        "initial_2500_attempt_cost_usd": initial_attempt_cost,
        "replacement_attempt_cost_usd": replacement_cost,
        "initial_model_ledger_usd": initial_model_cost,
        "model_ledger_before_replacement_usd": before_cost, "model_ledger_after_usd": after_model,
        "model_ledger_delta_since_initial_usd": after_model - initial_model_cost,
        "model_extension_cap_usd": 1.0,
        "model_ledger_before_usd": initial_model_cost,
        "initial_project_ledger_usd": initial_project_cost,
        "project_ledger_before_usd": initial_project_cost,
        "project_ledger_before_replacement_usd": before_project, "project_ledger_after_usd": after_project,
        "project_cap_usd": 20.0,
        "max_completion_tokens": 8000,
        "superseded_attempt": "results/fastapi-restful-confirmation/superseded-incomplete-2500-tokens/",
        "protocol_amendment": "evaluation/FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_2.md",
    }
    (RESULT / "same-model-generation-cost.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    manifest_path = RESULT / "sample-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["same_model_raitg_amendment"] = details
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
