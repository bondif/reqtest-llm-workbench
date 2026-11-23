"""Generate the preregistered matched ReqTest/RAITG comparison on RAITG v5 SUT4."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RAITG = ROOT / "data/cache/TestCaseGen_Research"
RESULT = Path(os.environ.get(
    "REQTEST_RAITG_RESULT_DIR", str(ROOT / "results/raitg-task-manager-comparison")
)).resolve()
SUT_SOURCE = RAITG / "repo/fastapi-task-manager"
HARNESS = ROOT / "evaluation/raitg_task_manager_harness"
MODEL = os.environ.get("REQTEST_RAITG_MODEL", "openai/gpt-oss-20b")
ARMS = ("raitg_reqonly", "raitg_full", "reqtest_traceable", "reqtest_contract")
PUBLISHED_ARMS = ("raitg_published_reqonly", "raitg_published_full")
SCORE_ARMS = ARMS + PUBLISHED_ARMS


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exceeds_test_time_budget(code: str, seconds: int = 60) -> bool:
    """Reject statically obvious long sleeps beyond RAITG scorer's 60s timeout."""
    import ast
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    def estimate(node, multiplier=1):
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Name) and node.iter.func.id == "range":
            if node.iter.args and isinstance(node.iter.args[0], ast.Constant) and isinstance(node.iter.args[0].value, int):
                multiplier *= max(0, node.iter.args[0].value)
        total = 0
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "sleep" and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, (int, float)):
            total += multiplier * node.args[0].value
        for child in ast.iter_child_nodes(node):
            total += estimate(child, multiplier)
        return total
    return estimate(tree) >= seconds


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def manifest() -> tuple[list[dict], dict]:
    dataset_path = RAITG / "datasets/fastapi_task_manager.json"
    mutants_path = RAITG / "mutants_frozen/sut4_mutants.json"
    requirements = [r for r in json.loads(dataset_path.read_text(encoding="utf-8"))
                    if r["target_app"] == "fastapi-task-manager"]
    mutants = json.loads(mutants_path.read_text(encoding="utf-8"))
    if len(requirements) != 40 or len(mutants) != 54:
        raise RuntimeError(f"Unexpected frozen sample size: {len(requirements)} reqs, {len(mutants)} mutants")
    return requirements, {
        "raitg_commit": __import__("subprocess").check_output(
            ["git", "-C", str(RAITG), "rev-parse", "HEAD"], text=True).strip(),
        "dataset_sha256": sha(dataset_path), "mutants_sha256": sha(mutants_path),
        "sut_source_sha256": sha(SUT_SOURCE / "app/main.py"),
        "requirements": [r["id"] for r in requirements],
        "mutant_ids": [m["id"] for m in mutants], "sample_size_requirements": 40,
        "sample_size_mutants": 54,
    }


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in {"generate", "score"}:
        raise SystemExit("Usage: python evaluation/run_raitg_reqtest_comparison.py generate|score")
    mode = sys.argv[1]
    requirements, provenance = manifest()
    RESULT.mkdir(parents=True, exist_ok=True)
    (RESULT / "sample-manifest.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    if mode == "score":
        score(requirements, provenance)
        return
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no API call was made")

    # Import only after requiring a Groq key, and cap the remaining model budget
    # for this run while the client's global project ceiling is $20.
    from reqtest.llm import ChatCompletions, GROQ_MODEL_LEDGER, GROQ_MODEL_PRICING
    from reqtest.restestbench import ReqTestTool

    if MODEL not in GROQ_MODEL_LEDGER or MODEL not in GROQ_MODEL_PRICING:
        raise SystemExit(f"Unsupported budgeted Groq model: {MODEL}")
    model_ledger = ROOT / GROQ_MODEL_LEDGER[MODEL]
    prior_model_spend = json.loads(model_ledger.read_text(encoding="utf-8"))["total_cost_usd"]
    os.environ["REQTEST_BASE_URL"] = "https://api.groq.com/openai/v1"
    os.environ["REQTEST_MODEL"] = MODEL
    os.environ["REQTEST_BUDGET_LEDGER"] = str(model_ledger)
    os.environ["REQTEST_TOTAL_BUDGET_LEDGER"] = "results/groq-budget-total.json"
    extension_cap = float(os.environ.get("REQTEST_RAITG_EXTENSION_CAP_USD", "2.0"))
    if extension_cap <= 0:
        raise SystemExit("REQTEST_RAITG_EXTENSION_CAP_USD must be positive")
    os.environ["REQTEST_MAX_COST_USD"] = str(prior_model_spend + extension_cap)
    os.environ["REQTEST_MAX_COMPLETION_TOKENS"] = "2500"
    os.environ["REQTEST_USE_RUNTIME_OPENAPI"] = "0"
    client = ChatCompletions(MODEL, max_cost_usd=prior_model_spend + extension_cap, max_completion_tokens=2500)

    # Load the official RAITG v5 prompt, parser, and deterministic verifier.
    scripts = RAITG / "scripts"
    sys.path.insert(0, str(scripts))
    import prompts, verify, json_extract  # type: ignore

    class BudgetedRAITGAdapter:
        def __init__(self):
            self.calls = []

        def complete(self, prompt: str, *, max_output_tokens: int = 2500):
            text, meta = client.generate(prompt, temperature=0.0)
            from llm_adapter import LLMResponse  # type: ignore
            usage = meta["usage"]
            response = LLMResponse(text=text, backend="groq", model=MODEL,
                                   input_tokens=int(usage["prompt_tokens"]),
                                   output_tokens=int(usage["completion_tokens"]),
                                   latency_ms=int(meta["latency_seconds"] * 1000), metadata={})
            self.calls.append({"input_tokens": response.input_tokens,
                               "output_tokens": response.output_tokens,
                               "latency_ms": response.latency_ms})
            return response

    adapter = BudgetedRAITGAdapter()
    for arm in ARMS:
        for req in requirements:
            out_dir = RESULT / "generated" / arm
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{req['id']}.py"
            log_path = out_dir / f"{req['id']}.json"
            if log_path.exists():
                # Preserve successful generations, but let an interrupted or
                # dependency-failed run retry the requirement on resumption.
                try:
                    previous = json.loads(log_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    previous = {}
                if previous.get("status") == "complete" and out_path.exists():
                    continue
            started = time.perf_counter()
            call_start = len(adapter.calls)
            audit = {"arm": arm, "requirement_id": req["id"], "model": MODEL,
                     "temperature": 0, "status": "started"}
            try:
                if arm.startswith("raitg_"):
                    condition = arm.removeprefix("raitg_")
                    prompt = prompts.compose_prompt(req, target_framework="pytest", **(
                        {"mode": "full", "inject_source": False} if condition == "reqonly"
                        else {"mode": "full"}))
                    response = adapter.complete(prompt)
                    try:
                        doc = json_extract.extract_json(response.text)
                        if not isinstance(doc, dict):
                            raise ValueError("RAITG output was not a JSON object")
                    except Exception:
                        doc = {"requirement_id": req["id"], "reasoning": "unparsed", "tests": [],
                               "_raw_response": response.text[:2000]}
                    before = verify.verify(doc, req["id"])
                    repair_calls = 0
                    if not before.ok:
                        repaired = adapter.complete(prompts.repair_prompt(req, json.dumps(doc), before.violations))
                        repair_calls = 1
                        try:
                            candidate = json_extract.extract_json(repaired.text)
                            after = verify.verify(candidate, req["id"])
                            if isinstance(candidate, dict) and (after.ok or len(after.violations) <= len(before.violations)):
                                doc = candidate
                        except Exception:
                            pass
                    tests = doc.get("tests", []) if isinstance(doc, dict) else []
                    code = "\n\n".join(t.get("executable", "") for t in tests if isinstance(t, dict))
                    audit.update({"verification_initial_ok": before.ok,
                                  "verification_initial_violations": before.violations,
                                  "repair_calls": repair_calls, "test_count": len(tests),
                                  "raw_response": response.text,
                                  "inference_calls": adapter.calls[call_start:]})
                else:
                    tool = ReqTestTool()
                    tool.strategy = "contract" if arm == "reqtest_contract" else "traceable"
                    tool.client = client
                    spec_file = out_dir / "openapi.json"
                    if not spec_file.exists():
                        source_copy = out_dir / "sut"
                        if not source_copy.exists():
                            shutil.copytree(SUT_SOURCE, source_copy)
                        sys.path.insert(0, str(source_copy))
                        # Obtain the exact service OpenAPI schema without starting a server.
                        import importlib
                        old_path = list(sys.path)
                        sys.path.insert(0, str(source_copy))
                        try:
                            mod = importlib.import_module("app.main")
                            schema = mod.app.openapi()
                        finally:
                            sys.path[:] = old_path
                            for key in list(sys.modules):
                                if key == "app" or key.startswith("app."):
                                    del sys.modules[key]
                        spec_file.write_text(json.dumps(schema), encoding="utf-8")
                    spec_file.write_text(spec_file.read_text(encoding="utf-8"), encoding="utf-8")
                    # Contract adapter consumes the standard OpenAPI JSON file.
                    if arm == "reqtest_contract":
                        import importlib
                        old_path = list(sys.path)
                        source_copy = out_dir / "sut"
                        if str(source_copy.parent) not in sys.path:
                            sys.path.insert(0, str(source_copy))
                        try:
                            mod = importlib.import_module("app.main")
                            spec_file.write_text(json.dumps(mod.app.openapi()), encoding="utf-8")
                        finally:
                            sys.path[:] = old_path
                            for key in list(sys.modules):
                                if key == "app" or key.startswith("app."):
                                    del sys.modules[key]
                    cost = tool.generate_test(req["statement"], str(out_path), str(out_dir),
                                              str(spec_file), "", "http://testserver")
                    code = out_path.read_text(encoding="utf-8")
                    audit["reported_cost_delta"] = cost
                out_path.write_text(code.strip() + "\n" if code.strip() else "# no executable generated test\n",
                                    encoding="utf-8")
                audit.update({"status": "complete", "elapsed_seconds": time.perf_counter() - started,
                              "generated_sha256": sha(out_path), "generated_file": out_path.name})
            except Exception as exc:
                audit.update({"status": "error", "error_type": type(exc).__name__, "error": str(exc)[:1200]})
                out_path.write_text("# generation error\n", encoding="utf-8")
            log_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
            print(f"{arm} {req['id']} {audit['status']} cost=${client.spent_usd-prior_model_spend:.4f}", flush=True)
    (RESULT / "generation-cost.json").write_text(json.dumps({
        "model": MODEL, "extension_cost_usd": client.spent_usd - prior_model_spend,
        "model_total_cost_usd": client.spent_usd, "project_total_cost_usd": client.project_spent_usd,
        "extension_cap_usd": extension_cap, "prior_model_spend_usd": prior_model_spend,
        "project_cap_usd": 20.0,
    }, indent=2), encoding="utf-8")


def score(requirements: list[dict], provenance: dict) -> None:
    """Run all generated suites on original plus all 54 mutants and retain per-case kills."""
    import csv
    import importlib.metadata
    import subprocess
    import tempfile
    import platform
    import re

    suites = RESULT / "suites"
    scores = {}
    mutants = json.loads((RAITG / "mutants_frozen/sut4_mutants.json").read_text(encoding="utf-8"))
    provenance["runtime"] = {"python": platform.python_version(),
                             "packages": {name: importlib.metadata.version(name)
                                          for name in ("fastapi", "sqlalchemy", "pydantic", "pytest", "httpx", "requests")}}
    provenance["test_runtime_limit_seconds"] = 60
    (RESULT / "sample-manifest.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    for arm in SCORE_ARMS:
        target = RESULT / "scoring-sut" / arm
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(SUT_SOURCE, target)
        (target / "conftest.py").write_text((HARNESS / "conftest.py").read_text(encoding="utf-8"), encoding="utf-8")
        suite = suites / arm
        if suite.exists():
            shutil.rmtree(suite)
        suite.mkdir(parents=True, exist_ok=True)
        invalid_time_budget = []
        for req in requirements:
            if arm in PUBLISHED_ARMS:
                condition = "reqonly" if arm.endswith("reqonly") else "full"
                published = RAITG / "results_v5/runs/seed1" / condition / f"{condition}_{req['id']}.json"
                code = "\n\n".join(
                    t.get("executable", "") for t in json.loads(published.read_text(encoding="utf-8"))
                    .get("doc", {}).get("tests", []) if isinstance(t, dict))
            else:
                source = RESULT / "generated" / arm / f"{req['id']}.py"
                code = source.read_text(encoding="utf-8") if source.exists() else "# missing generation\n"
            if not code.strip() or code.strip().startswith("# no executable") or code.strip().startswith("# generation error"):
                invalid_time_budget.append(req["id"])
                continue
            if exceeds_test_time_budget(code):
                invalid_time_budget.append(req["id"])
                continue
            (suite / f"test_{req['id'].lower()}.py").write_text(code, encoding="utf-8")
        shutil.copy2(HARNESS / "conftest.py", suite / "conftest.py")
        env = os.environ.copy()
        inherited_pythonpath = [
            str((Path(item) if Path(item).is_absolute() else ROOT / item).resolve())
            for item in env.get("PYTHONPATH", "").split(os.pathsep) if item
        ]
        env["PYTHONPATH"] = os.pathsep.join(
            item for item in (str(target), str(ROOT), *inherited_pythonpath) if item
        )
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        env["PYTEST_ADDOPTS"] = ""
        def run():
            command = [sys.executable, "-m", "pytest", str(suite), "-q", "--tb=no", "--no-header"]
            try:
                return subprocess.run(command, cwd=target, env=env, capture_output=True,
                                      text=True, timeout=90)
            except subprocess.TimeoutExpired as exc:
                def as_text(value):
                    if value is None:
                        return ""
                    return value.decode(errors="replace") if isinstance(value, bytes) else value
                # A mutant that times out is unresolved and cannot be counted
                # as killed. Continue scoring the remaining mutants.
                return subprocess.CompletedProcess(command, 124, as_text(exc.stdout),
                                                    as_text(exc.stderr) + "\nSCORER_TIMEOUT_90S")
        baseline = run()
        if baseline.returncode == 124:
            raise RuntimeError(f"Original-service baseline timed out for {arm}; refusing mutant scoring")
        base_failed = {m.group(1) for line in baseline.stdout.splitlines()
                       if (m := re.match(r"^(?:FAILED|ERROR)\s+(\S+)", line))}
        setup_failure = ("ImportError while loading conftest" in baseline.stdout + baseline.stderr)
        if baseline.returncode >= 2 and (setup_failure or not base_failed):
            raise RuntimeError(
                f"Scorer setup/collection failed for {arm} (pytest exit {baseline.returncode}); "
                f"refusing to score mutants. stdout={baseline.stdout[-2000:]!r}; "
                f"stderr={baseline.stderr[-1000:]!r}"
            )
        valid_reqs = {r["id"] for r in requirements if r["id"] not in invalid_time_budget
                      and not any(f"test_{r['id'].lower()}.py" in x for x in base_failed)}
        per_req = {r["id"]: {"valid_on_original": r["id"] in valid_reqs, "killed_mutants": []}
                   for r in requirements}
        records = []
        originals = {rel: (target / rel).read_text(encoding="utf-8")
                     for rel in sorted({m["file"] for m in mutants})}
        for i, mutant in enumerate(mutants, 1):
            (target / mutant["file"]).write_text(mutant["mutated_src"], encoding="utf-8")
            try:
                result = run()
                timed_out = result.returncode == 124
                failed = {m.group(1) for line in result.stdout.splitlines()
                          if (m := re.match(r"^(?:FAILED|ERROR)\s+(\S+)", line))}
                delta = set() if timed_out else failed - base_failed
                killed_ids = []
                for req in requirements:
                    if req["id"] in valid_reqs and any(f"test_{req['id'].lower()}.py" in node for node in delta):
                        per_req[req["id"]]["killed_mutants"].append(mutant["id"])
                        killed_ids.append(req["id"])
                records.append({"mutant_id": mutant["id"], "killed": bool(killed_ids),
                                "timed_out": timed_out,
                                "failing_requirements": killed_ids, "pytest_returncode": result.returncode})
            finally:
                (target / mutant["file"]).write_text(originals[mutant["file"]], encoding="utf-8")
            if i % 10 == 0 or i == len(mutants):
                print(f"score {arm} {i}/{len(mutants)}", flush=True)
        totals = {"mutants": len(mutants), "killed": sum(x["killed"] for x in records),
                  "valid_requirements": len(valid_reqs), "requirements": len(requirements),
                  "invalid_over_60s_or_empty": invalid_time_budget,
                  "baseline_returncode": baseline.returncode,
                  "scorer_setup_failure": False}
        scores[arm] = {"summary": totals, "requirements": per_req, "mutants": records,
                       "baseline_stdout": baseline.stdout[-4000:], "baseline_stderr": baseline.stderr[-1500:]}
        (RESULT / f"scores-{arm}.json").write_text(json.dumps(scores[arm], indent=2), encoding="utf-8")
    (RESULT / "scores-all.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
