"""Generate and score matched ReqTest/RAITG outputs on public RAITG v5 services."""
from __future__ import annotations

import csv
import ast
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import GROQ_MODEL_LEDGER
RAITG = ROOT / "data/cache/TestCaseGen_Research"
FOUR = ROOT / "results/raitg-four-app-comparison"
RESULT = ROOT / "results/raitg-remaining-apps"
MODEL = os.environ.get("RAITG_MODEL", "openai/gpt-oss-20b")
EXPERIMENT = os.environ.get("RAITG_EXPERIMENT_NAME", "raitg-remaining-apps")
SERVICE_SET = os.environ.get("RAITG_SERVICE_SET", "remaining")
RESULT = ROOT / "results" / EXPERIMENT
ALL_APPS = {"httpbin": ("sut1_httpbin", "sut1_mutants.json"),
            "fastapi-restful": ("sut2_fastapi_restful", "sut2_mutants.json"),
            "flaskr": ("sut3_flaskr", "sut3_mutants.json"),
            "fastapi-task-manager": ("sut4_fastapi_task_manager", "sut4_mutants.json")}
APPS = ALL_APPS if SERVICE_SET == "all" else {app: ALL_APPS[app] for app in ("httpbin", "flaskr")}
ALL_GENERATED_ARMS = ("reqtest_traceable", "reqtest_source_rag", "raitg_gptoss_reqonly", "raitg_gptoss_full")
GENERATED_ARMS = tuple(x.strip() for x in os.environ.get("RAITG_GENERATED_ARMS", ",".join(ALL_GENERATED_ARMS)).split(",") if x.strip())
if not GENERATED_ARMS or set(GENERATED_ARMS) - set(ALL_GENERATED_ARMS):
    raise ValueError(f"RAITG_GENERATED_ARMS must be a non-empty subset of {ALL_GENERATED_ARMS}")
PUBLISHED_ARMS = ("raitg_published_reqonly", "raitg_published_full") if os.environ.get("RAITG_SCORE_PUBLISHED", "1") != "0" else ()
ARMS = GENERATED_ARMS + PUBLISHED_ARMS
MAX_COMPLETION_TOKENS = int(os.environ.get("RAITG_MAX_COMPLETION_TOKENS", "8000"))
EMPTY_SHA = hashlib.sha256(b"").hexdigest()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_inputs():
    all_rows = json.loads((RAITG / "datasets/combined.json").read_text(encoding="utf-8"))
    requirements = {app: [r for r in all_rows if r["target_app"] == app] for app in APPS}
    mutants = {app: json.loads((RAITG / "mutants_frozen" / mf).read_text(encoding="utf-8"))
               for app, (_, mf) in APPS.items()}
    expected = {"httpbin": (49, 161), "fastapi-restful": (40, 46),
                "flaskr": (43, 32), "fastapi-task-manager": (40, 54)}
    for app in APPS:
        if (len(requirements[app]), len(mutants[app])) != expected[app]:
            raise RuntimeError(f"Unexpected frozen sample size for {app}: "
                               f"{len(requirements[app])} requirements / {len(mutants[app])} mutants")
    manifest = {"protocol": os.environ.get("RAITG_PROTOCOL_PATH", "evaluation/RAITG_REMAINING_APPS_PROTOCOL.md"),
                "raitg_commit": subprocess.check_output(["git", "-C", str(RAITG), "rev-parse", "HEAD"], text=True).strip(),
                "dataset_sha256": sha(RAITG / "datasets/combined.json"),
                "provider": "Groq", "model": MODEL, "temperature": 0,
                "sample_sizes": {app: {"requirements": len(requirements[app]), "mutants": len(mutants[app])}
                                 for app in APPS},
                "requirement_ids": {app: [r["id"] for r in rows] for app, rows in requirements.items()},
                "mutant_ids": {app: [m["id"] for m in rows] for app, rows in mutants.items()},
                "generated_arms": list(GENERATED_ARMS),
                "reasoning_effort": "none (Groq model default; no chain-of-thought prompt)" if MODEL == "qwen/qwen3.8-27b" else None,
                "mutated_source_sha256": {
                    app: {f: sha(FOUR / "suts" / sut / f) for f in {m["file"] for m in rows}}
                    for app, rows in mutants.items() for sut, _ in [APPS[app]]}}
    return requirements, mutants, manifest


def generate(requirements: dict, manifest: dict) -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no API call was made")
    if MODEL not in GROQ_MODEL_LEDGER:
        raise SystemExit(f"No verified Groq pricing/ledger configuration for model {MODEL!r}; no inference attempted")
    ledger = ROOT / GROQ_MODEL_LEDGER[MODEL]
    project = ROOT / "results/groq-budget-total.json"
    cost_file = RESULT / "generation-cost.json"
    if cost_file.exists():
        cost_audit = json.loads(cost_file.read_text(encoding="utf-8"))
        baseline_model = float(cost_audit["extension_start_model_usd"])
        baseline_project = float(cost_audit["extension_start_project_usd"])
        extension_cap = float(cost_audit.get("model_extension_cap_usd", os.environ.get("RAITG_MODEL_EXTENSION_CAP_USD", "2.0")))
    else:
        baseline_model = float(json.loads(ledger.read_text(encoding="utf-8"))["total_cost_usd"])
        baseline_project = float(json.loads(project.read_text(encoding="utf-8"))["total_cost_usd"])
        cost_file.parent.mkdir(parents=True, exist_ok=True)
        extension_cap = float(os.environ.get("RAITG_MODEL_EXTENSION_CAP_USD", "2.0"))
        cost_file.write_text(json.dumps({"provider": "Groq", "model": MODEL,
                                         "extension_start_model_usd": baseline_model,
                                         "extension_start_project_usd": baseline_project,
                                         "model_extension_cap_usd": extension_cap,
                                         "project_hard_cap_usd": 20.0,
                                         "status": "in_progress"}, indent=2), encoding="utf-8")
    model_cap = baseline_model + extension_cap
    os.environ.update({"REQTEST_BASE_URL": "https://api.groq.com/openai/v1",
                       "REQTEST_MODEL": MODEL,
                       "REQTEST_BUDGET_LEDGER": str(ledger),
                       "REQTEST_TOTAL_BUDGET_LEDGER": str(project),
                       "REQTEST_MAX_COST_USD": str(model_cap),
                       "REQTEST_PROJECT_COST_LIMIT_USD": "20",
                       "REQTEST_MAX_COMPLETION_TOKENS": str(MAX_COMPLETION_TOKENS),
                       "REQTEST_USE_RUNTIME_OPENAPI": "0"})
    from reqtest.llm import ChatCompletions
    from reqtest.restestbench import ReqTestTool
    client = ChatCompletions(MODEL, max_cost_usd=model_cap, max_completion_tokens=MAX_COMPLETION_TOKENS)
    RESULT.mkdir(parents=True, exist_ok=True)
    (RESULT / "sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    # ReqTest traceable uses requirements only; an empty spec is supplied because the
    # tool API requires a spec path even when the selected strategy does not use it.
    empty_spec = RESULT / "no-openapi-for-traceable.json"
    empty_spec.write_text("{}\n", encoding="utf-8")
    for arm in ("reqtest_traceable", "reqtest_source_rag"):
        if arm not in GENERATED_ARMS:
            continue
        strategy = "source_rag" if arm == "reqtest_source_rag" else "traceable"
        os.environ["REQTEST_STRATEGY"] = strategy
        tool = ReqTestTool()
        tool.client = client
        for app, rows in requirements.items():
            out_dir = RESULT / "generated" / arm / app
            out_dir.mkdir(parents=True, exist_ok=True)
            if strategy == "source_rag":
                os.environ["REQTEST_SOURCE_ROOT"] = str(FOUR / "suts" / APPS[app][0])
            for req in rows:
                source, log = out_dir / f"{req['id']}.py", out_dir / f"{req['id']}.json"
                if log.exists() and json.loads(log.read_text(encoding="utf-8")).get("status") in {"complete", "error"}:
                    continue  # Preserve terminal outcomes; never retry an uncertain provider request implicitly.
                started = time.perf_counter()
                audit = {"arm": arm, "app": app, "requirement_id": req["id"],
                         "strategy": strategy, "provider": "Groq", "model": MODEL,
                         "temperature": 0, "max_completion_tokens": MAX_COMPLETION_TOKENS}
                try:
                    before = client.spent_usd
                    reported = tool.generate_test(req["statement"], str(source), str(out_dir), str(empty_spec), "",
                                                  "http://127.0.0.1:8000")
                    audit.update({"status": "complete", "reported_cost_delta": reported,
                                  "ledger_cost_delta": client.spent_usd - before,
                                  "source_sha256": sha(source), "elapsed_seconds": time.perf_counter() - started})
                except Exception as exc:
                    source.write_text("# generation error\n", encoding="utf-8")
                    audit.update({"status": "error", "error_type": type(exc).__name__, "error": str(exc)[:1000],
                                  "elapsed_seconds": time.perf_counter() - started})
                log.write_text(json.dumps(audit, indent=2), encoding="utf-8")
                print(f"ReqTest {app} {req['id']} {audit['status']}", flush=True)
                is_capacity_503 = ("HTTP 503" in audit.get("error", "") and
                                   "over capacity" in audit.get("error", ""))
                if "outcome is uncertain" in audit.get("error", "") and not (
                        os.environ.get("RAITG_CONTINUE_ON_503") == "1" and is_capacity_503):
                    raise SystemExit("Stopping after an uncertain provider outcome; inspect and reconcile the retained budget reservation before resuming.")

    scripts = RAITG / "scripts"
    sys.path.insert(0, str(scripts))
    import prompts, verify, json_extract  # type: ignore
    for app, rows in requirements.items():
        for arm in ("raitg_gptoss_reqonly", "raitg_gptoss_full"):
            if arm not in GENERATED_ARMS:
                continue
            condition = arm.removeprefix("raitg_gptoss_")
            out_dir = RESULT / "generated" / arm / app
            out_dir.mkdir(parents=True, exist_ok=True)
            for req in rows:
                source, log = out_dir / f"{req['id']}.py", out_dir / f"{req['id']}.json"
                if log.exists() and json.loads(log.read_text(encoding="utf-8")).get("status") in {"complete", "error"}:
                    continue  # Preserve terminal outcomes; never retry an uncertain provider request implicitly.
                started = time.perf_counter()
                calls = []

                def complete(prompt: str) -> str:
                    text, meta = client.generate(prompt, temperature=0.0)
                    use = meta["usage"]
                    calls.append({"prompt_tokens": int(use.get("prompt_tokens", 0)),
                                  "completion_tokens": int(use.get("completion_tokens", 0)),
                                  "estimated_cost_usd": meta.get("estimated_cost_usd"),
                                  "latency_seconds": meta.get("latency_seconds")})
                    return text

                audit = {"arm": arm, "app": app, "requirement_id": req["id"], "provider": "Groq",
                         "model": MODEL, "temperature": 0, "max_completion_tokens": MAX_COMPLETION_TOKENS,
                         "reasoning_effort": "none (Groq model default)" if MODEL == "qwen/qwen3.8-27b" else None,
                         "status": "started"}
                try:
                    raw = complete(prompts.compose_prompt(req, target_framework="pytest", mode="full",
                                                          inject_source=condition == "full"))
                    try:
                        doc = json_extract.extract_json(raw)
                        if not isinstance(doc, dict):
                            raise ValueError("output was not a JSON object")
                    except Exception:
                        doc = {"requirement_id": req["id"], "tests": []}
                    initial = verify.verify(doc, req["id"])
                    repair_accepted = False
                    if not initial.ok:
                        repaired = complete(prompts.repair_prompt(req, json.dumps(doc), initial.violations))
                        try:
                            candidate = json_extract.extract_json(repaired)
                            after = verify.verify(candidate, req["id"])
                            if isinstance(candidate, dict) and (after.ok or len(after.violations) <= len(initial.violations)):
                                doc, repair_accepted = candidate, True
                        except Exception:
                            pass
                    tests = doc.get("tests", []) if isinstance(doc, dict) else []
                    code = "\n\n".join(t.get("executable", "") for t in tests if isinstance(t, dict))
                    source.write_text(code.strip() + "\n" if code.strip() else "# no executable generated test\n",
                                      encoding="utf-8")
                    audit.update({"status": "complete", "test_count": len(tests),
                                  "verification_initial_ok": initial.ok,
                                  "verification_initial_violations": initial.violations,
                                  "repair_attempted": len(calls) > 1, "repair_accepted": repair_accepted,
                                  "raw_response_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                                  "generated_sha256": sha(source), "inference_calls": calls,
                                  "elapsed_seconds": time.perf_counter() - started})
                except Exception as exc:
                    source.write_text("# generation error\n", encoding="utf-8")
                    audit.update({"status": "error", "error_type": type(exc).__name__,
                                  "error": str(exc)[:1000], "inference_calls": calls,
                                  "elapsed_seconds": time.perf_counter() - started})
                log.write_text(json.dumps(audit, indent=2), encoding="utf-8")
                print(f"RAITG {app} {arm} {req['id']} {audit['status']} calls={len(calls)}", flush=True)
                is_capacity_503 = ("HTTP 503" in audit.get("error", "") and
                                   "over capacity" in audit.get("error", ""))
                if "outcome is uncertain" in audit.get("error", "") and not (
                        os.environ.get("RAITG_CONTINUE_ON_503") == "1" and is_capacity_503):
                    raise SystemExit("Stopping after an uncertain provider outcome; inspect and reconcile the retained budget reservation before resuming.")
    final_model = float(json.loads(ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    final_project = float(json.loads(project.read_text(encoding="utf-8"))["total_cost_usd"])
    audit = {"provider": "Groq", "model": MODEL, "extension_start_model_usd": baseline_model,
             "extension_end_model_usd": final_model, "extension_model_cost_usd": final_model - baseline_model,
             "model_extension_cap_usd": extension_cap, "extension_start_project_usd": baseline_project,
             "extension_end_project_usd": final_project, "project_hard_cap_usd": 20.0,
             "max_completion_tokens": MAX_COMPLETION_TOKENS,
             "generated_arms": list(GENERATED_ARMS)}
    cost_file.write_text(json.dumps(audit, indent=2), encoding="utf-8")


def load_builder():
    path = RAITG / "scoring_v2/extract_and_build.py"
    spec = importlib.util.spec_from_file_location("raitg_extract_and_build_remaining", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def has_active_toplevel(path: Path) -> bool:
    """Match RAITG v5's known-good rule for executable assertion scripts."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return False
    return any(not isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef,
                                     ast.AsyncFunctionDef, ast.ClassDef)) for node in tree.body)


def score_mutants(app: str, suite: Path, mutants: list[dict], env: dict):
    sut, _ = APPS[app]
    app_path = FOUR / "suts" / sut
    originals = {name: (app_path / name).read_bytes() for name in {m["file"] for m in mutants}}

    def run():
        return subprocess.run([sys.executable, "-m", "pytest", "--tb=no", "-q", "--no-header",
                               str(suite), "-p", "no:cacheprovider"], cwd=app_path, env=env,
                              capture_output=True, text=True, timeout=60)

    import re
    def failures(output: str) -> set[str]:
        return {m.group(1) for line in output.splitlines() if (m := re.match(r"(?:FAILED|ERROR)\s+(\S+)", line))}

    baseline = run()
    base_fail = failures(baseline.stdout)
    rows, killed, survived, errors = [], 0, 0, 0
    if baseline.returncode not in (0, 1, 5):
        raise RuntimeError(f"{app} baseline collection failed: {baseline.stdout[-1000:]} {baseline.stderr[-1000:]}")
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    done, progress_lock = 0, Lock()

    def score_one(item):
        nonlocal done
        i, mutant = item
        record = {"mutant_id": mutant["id"], "operator": mutant["operator"],
                  "file": mutant["file"], "line": mutant["lineno"]}
        try:
            with tempfile.TemporaryDirectory(prefix=f"reqtest-{app}-mutant-") as tmp:
                clone = Path(tmp) / "sut"
                shutil.copytree(app_path, clone)
                (clone / mutant["file"]).write_text(mutant["mutated_src"], encoding="utf-8")
                worker_env = env.copy()
                worker_env["RAITG_SUT_PATH"] = str(clone)
                worker_env["PYTHONPATH"] = os.pathsep.join(
                    str(clone) if Path(p) == app_path else p for p in env["PYTHONPATH"].split(os.pathsep))
                result = subprocess.run([sys.executable, "-m", "pytest", "--tb=no", "-q", "--no-header",
                                         str(suite), "-p", "no:cacheprovider"], cwd=clone, env=worker_env,
                                        capture_output=True, text=True, timeout=60)
                new_fail = failures(result.stdout) - base_fail
                is_killed = bool(new_fail) or (result.returncode not in (0, 5) and not base_fail
                                                and result.returncode != baseline.returncode)
                record.update({"killed": "1" if is_killed else "0",
                               "failing_tests": ";".join(sorted(new_fail))[:10000]})
        except subprocess.TimeoutExpired:
            record.update({"killed": "1", "failing_tests": "TIMEOUT"})
        except Exception as exc:
            record.update({"killed": "N/A", "failing_tests": f"{type(exc).__name__}:{exc}"[:1000]})
        with progress_lock:
            done += 1
            if done % 20 == 0 or done == len(mutants):
                print(f"  {app}: scored {done}/{len(mutants)} mutants", flush=True)
        return record

    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(score_one, enumerate(mutants, 1)))
    for row in rows:
        killed += int(row["killed"] == "1")
        survived += int(row["killed"] == "0")
        errors += int(row["killed"] == "N/A")
    return rows, killed, survived, errors


def score(requirements: dict, mutants: dict, manifest: dict) -> None:
    builder = load_builder()
    summary = {"arms": {}, "services": {}}
    for app, rows in requirements.items():
        sut, _ = APPS[app]
        harness = FOUR / "official-harness" / sut
        app_path = FOUR / "suts" / sut
        service_mutants = mutants[app]
        summary["services"][app] = {"requirements": len(rows), "mutants": len(service_mutants)}
        for arm in ARMS:
            suite = RESULT / "suites" / app / arm
            if suite.exists():
                shutil.rmtree(suite)
            suite.mkdir(parents=True)
            for name in ("conftest.py", "app.py", "_pristine_players.db"):
                if (harness / name).exists():
                    shutil.copy2(harness / name, suite / name)
            missing, valid, invalid = [], [], {}
            for req in rows:
                if arm.startswith("raitg_published_"):
                    cond = "reqonly" if arm.endswith("reqonly") else "full"
                    artifact = RAITG / "results_v5/runs/seed1" / cond / f"{cond}_{req['id']}.json"
                    doc = json.loads(artifact.read_text(encoding="utf-8")).get("doc", {})
                    code = "\n\n".join(t.get("executable", "") for t in doc.get("tests", []) if isinstance(t, dict))
                    code = builder.strip_toplevel_calls(builder.unfence(code))
                else:
                    path = RESULT / "generated" / arm / app / f"{req['id']}.py"
                    code = path.read_text(encoding="utf-8") if path.exists() else ""
                    if arm.startswith("raitg_"):
                        code = builder.strip_toplevel_calls(builder.unfence(code))
                if not code.strip() or code.strip().startswith("# no executable") or code.strip().startswith("# generation error"):
                    missing.append(req["id"])
                    continue
                (suite / f"test_{req['id'].lower()}.py").write_text(code, encoding="utf-8")
            env = os.environ.copy()
            env["PYTHONPATH"] = os.pathsep.join(map(str, (ROOT, app_path, harness)))
            env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
            for req in rows:
                test_path = suite / f"test_{req['id'].lower()}.py"
                if not test_path.exists():
                    invalid[req["id"]] = "no generated source"
                    continue
                try:
                    result = subprocess.run([sys.executable, "-m", "pytest", str(test_path), "-q", "--tb=short"],
                                            cwd=app_path, env=env, capture_output=True, text=True, timeout=60)
                except subprocess.TimeoutExpired:
                    invalid[req["id"]] = "timeout"
                    test_path.unlink()
                    continue
                if result.returncode == 0 or (result.returncode == 5 and has_active_toplevel(test_path)):
                    valid.append(req["id"])
                else:
                    invalid[req["id"]] = {"returncode": result.returncode,
                                           "diagnostic_tail": (result.stdout + result.stderr)[-600:]}
                    test_path.unlink()
            mutant_rows, killed, survived, errors = score_mutants(app, suite, service_mutants, env)
            out = RESULT / f"mutants-{app}-{arm}.csv"
            with out.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=("mutant_id", "operator", "file", "line", "killed", "failing_tests"))
                writer.writeheader()
                writer.writerows(mutant_rows)
            summary["arms"].setdefault(arm, {})[app] = {
                "valid_on_original": len(valid), "valid_requirement_ids": valid,
                "invalid_requirement_ids": list(invalid), "invalid_details": invalid,
                "missing_generation_ids": missing, "mutants": len(service_mutants),
                "scorable_mutants": killed + survived, "killed_mutants": killed,
                "survived_mutants": survived, "mutant_scoring_errors": errors,
                "mutation_score": killed / (killed + survived) if killed + survived else 0.0}
            print(f"{app} {arm}: valid {len(valid)}/{len(rows)}, mutants {killed}/{killed+survived}, errors {errors}", flush=True)
    manifest["scored_arms"] = list(ARMS)
    (RESULT / "sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (RESULT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("generate", "score"))
    args = parser.parse_args()
    requirements, mutants, manifest = load_inputs()
    if args.mode == "generate":
        generate(requirements, manifest)
    else:
        score(requirements, mutants, manifest)


if __name__ == "__main__":
    main()
