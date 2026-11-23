"""Second-service ReqTest/RAITG execution comparison on public RAITG v5 data."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RAITG = ROOT / "data/cache/TestCaseGen_Research"
RESULT = ROOT / "results/fastapi-restful-confirmation"
FOUR = ROOT / "results/raitg-four-app-comparison"
MODEL = "openai/gpt-oss-20b"
APPS = FOUR / "suts/sut2_fastapi_restful"
HARNESS = FOUR / "official-harness/sut2_fastapi_restful"
ARMS = ("reqtest_traceable", "reqtest_contract", "raitg_gptoss_reqonly", "raitg_gptoss_full",
        "raitg_published_reqonly", "raitg_published_full")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def get_inputs():
    rows = json.loads((RAITG / "datasets/combined.json").read_text(encoding="utf-8"))
    requirements = [r for r in rows if r["target_app"] == "fastapi-restful"]
    mutants_path = RAITG / "mutants_frozen/sut2_mutants.json"
    mutants = json.loads(mutants_path.read_text(encoding="utf-8"))
    if len(requirements) != 40 or len(mutants) != 46:
        raise RuntimeError(f"Expected 40 requirements and 46 mutants; got {len(requirements)}, {len(mutants)}")
    manifest = {
        "protocol": "evaluation/FASTAPI_RESTFUL_CONFIRMATORY_PROTOCOL.md",
        "raitg_commit": subprocess.check_output(["git", "-C", str(RAITG), "rev-parse", "HEAD"], text=True).strip(),
        "dataset_sha256": sha(RAITG / "datasets/combined.json"),
        "mutants_sha256": sha(mutants_path),
        "mutated_source_sha256": {m["file"]: hashlib.sha256((APPS / m["file"]).read_bytes()).hexdigest()
                                   for m in mutants},
        "requirement_ids": [r["id"] for r in requirements],
        "mutant_ids": [m["id"] for m in mutants],
        "model": MODEL, "provider": "Groq", "temperature": 0,
        "test_timeout_seconds": 45, "framework": "FastAPI TestClient via requests bridge",
    }
    return requirements, mutants, manifest


def get_schema() -> dict:
    old_path = list(sys.path)
    sys.path.insert(0, str(APPS))
    os.environ["STORAGE_PATH"] = str(HARNESS / "_pristine_players.db")
    try:
        from main import app
        return app.openapi()
    finally:
        sys.path[:] = old_path
        for key in list(sys.modules):
            if key == "main" or key.startswith("routes.") or key.startswith("services."):
                del sys.modules[key]


def generate(requirements: list[dict], manifest: dict) -> None:
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is required; no API call was made")
    from reqtest.llm import ChatCompletions
    from reqtest.restestbench import ReqTestTool

    ledger = ROOT / "results/groq-budget-ledger-20b.json"
    previous_model_total = float(json.loads(ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    os.environ.update({
        "REQTEST_BASE_URL": "https://api.groq.com/openai/v1",
        "REQTEST_MODEL": MODEL,
        "REQTEST_BUDGET_LEDGER": "results/groq-budget-ledger-20b.json",
        "REQTEST_TOTAL_BUDGET_LEDGER": "results/groq-budget-total.json",
        "REQTEST_MAX_COST_USD": str(previous_model_total + 2.0),
        "REQTEST_MAX_COMPLETION_TOKENS": "2500",
        "REQTEST_USE_RUNTIME_OPENAPI": "0",
    })
    client = ChatCompletions(MODEL, max_cost_usd=previous_model_total + 2.0, max_completion_tokens=2500)
    schema_path = RESULT / "openapi.json"
    schema_path.write_text(json.dumps(get_schema(), indent=2), encoding="utf-8")
    manifest["openapi_sha256"] = sha(schema_path)
    manifest["runtime"] = {"python": sys.version, "fastapi": __import__("fastapi").__version__}
    (RESULT / "sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    for arm, strategy in (("reqtest_traceable", "traceable"), ("reqtest_contract", "contract")):
        os.environ["REQTEST_STRATEGY"] = strategy
        tool = ReqTestTool()
        tool.client = client
        out_dir = RESULT / "generated" / arm
        out_dir.mkdir(parents=True, exist_ok=True)
        for req in requirements:
            source = out_dir / f"{req['id']}.py"
            log = out_dir / f"{req['id']}.json"
            if log.exists() and json.loads(log.read_text(encoding="utf-8")).get("status") == "complete":
                continue
            before = client.spent_usd
            started = time.perf_counter()
            audit = {"arm": arm, "requirement_id": req["id"], "status": "started", "strategy": strategy,
                     "model": MODEL, "temperature": 0}
            try:
                cost = tool.generate_test(req["statement"], str(source), str(out_dir), str(schema_path), "",
                                          "http://127.0.0.1:8000")
                code = source.read_text(encoding="utf-8")
                audit.update({"status": "complete", "reported_cost_delta": cost,
                              "generated_sha256": sha(source), "source_chars": len(code),
                              "elapsed_seconds": time.perf_counter() - started})
                contract_audit = source.with_suffix(".contract.json")
                if contract_audit.exists():
                    audit["contract_audit_sha256"] = sha(contract_audit)
            except Exception as exc:
                source.write_text("# generation error\n", encoding="utf-8")
                audit.update({"status": "error", "error_type": type(exc).__name__,
                              "error": str(exc)[:1000], "elapsed_seconds": time.perf_counter() - started})
            log.write_text(json.dumps(audit, indent=2), encoding="utf-8")
            print(f"{arm} {req['id']} {audit['status']} delta=${client.spent_usd-before:.5f}", flush=True)
    project = json.loads((ROOT / "results/groq-budget-total.json").read_text(encoding="utf-8"))
    (RESULT / "generation-cost.json").write_text(json.dumps({
        "model": MODEL, "extension_model_cost_usd": client.spent_usd - previous_model_total,
        "model_total_cost_usd": client.spent_usd, "project_total_cost_usd": project["total_cost_usd"],
        "extension_cap_usd": 2.0, "shared_project_cap_usd": 20.0,
    }, indent=2), encoding="utf-8")


def score(requirements: list[dict], mutants: list[dict], manifest: dict) -> None:
    (RESULT / "suites").mkdir(parents=True, exist_ok=True)
    manifest["runtime_packages"] = {}
    from importlib import metadata
    for package in ("fastapi", "starlette", "sqlalchemy", "pydantic", "pytest", "httpx", "requests"):
        manifest["runtime_packages"][package] = metadata.version(package)
    (RESULT / "sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    report = {"arms": {}, "sample_size_requirements": len(requirements), "sample_size_mutants": len(mutants)}
    build_path = RAITG / "scoring_v2/extract_and_build.py"
    build_spec = __import__("importlib.util", fromlist=["spec_from_file_location"]).spec_from_file_location(
        "raitg_extract_and_build", build_path)
    builder = __import__("importlib.util", fromlist=["module_from_spec"]).module_from_spec(build_spec)
    assert build_spec and build_spec.loader
    sys.modules[build_spec.name] = builder
    build_spec.loader.exec_module(builder)

    for arm in ARMS:
        suite = RESULT / "suites" / arm
        if suite.exists():
            shutil.rmtree(suite)
        suite.mkdir(parents=True)
        shutil.copy2(HARNESS / "conftest.py", suite / "conftest.py")
        shutil.copy2(HARNESS / "_pristine_players.db", suite / "_pristine_players.db")
        missing = []
        for req in requirements:
            if arm.startswith("raitg_published_"):
                condition = "reqonly" if arm.endswith("reqonly") else "full"
                artifact = RAITG / "results_v5/runs/seed1" / condition / f"{condition}_{req['id']}.json"
                doc = json.loads(artifact.read_text(encoding="utf-8")).get("doc", {})
                code = "\n\n".join(t.get("executable", "") for t in doc.get("tests", [])
                                    if isinstance(t, dict))
                code = builder.strip_toplevel_calls(builder.unfence(code))
            else:
                path = RESULT / "generated" / arm / f"{req['id']}.py"
                code = path.read_text(encoding="utf-8") if path.exists() else ""
            if not code.strip() or code.strip().startswith("# generation error"):
                missing.append(req["id"])
                continue
            (suite / f"test_{req['id'].lower()}.py").write_text(code, encoding="utf-8")

        # Verify each generated artifact independently on the pristine service.
        valid = []
        invalid = {}
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT) + os.pathsep + str(APPS)
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        for req in requirements:
            test_path = suite / f"test_{req['id'].lower()}.py"
            if not test_path.exists():
                invalid[req["id"]] = "no generated source"
                continue
            result = subprocess.run([sys.executable, "-m", "pytest", str(test_path), "-q", "--tb=short"],
                                    cwd=APPS, env=env, capture_output=True, text=True, timeout=45)
            if result.returncode == 0:
                valid.append(req["id"])
            else:
                invalid[req["id"]] = {"returncode": result.returncode,
                                       "diagnostic_tail": (result.stdout + result.stderr)[-500:]}
                # Exclude invalid tests from the aggregate mutant suite. Their
                # failures are reported above and cannot earn mutation kills.
                test_path.unlink()

        # RAITG scorer mutates one source at a time and compares against the same
        # suite's original failures. The result CSV retains per-mutant outcomes.
        out = RESULT / f"mutants-{arm}.csv"
        mutation_rows, killed, survived, errors = score_mutants(suite, mutants, env)
        with out.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=("mutant_id", "operator", "file", "line", "killed", "failing_tests"))
            writer.writeheader()
            writer.writerows(mutation_rows)
        report["arms"][arm] = {
            "valid_on_original": len(valid), "invalid_on_original": len(invalid),
            "valid_requirement_ids": valid, "invalid_requirement_ids": list(invalid),
            "missing_generation_ids": missing,
            "mutants": len(mutants), "scorable_mutants": killed + survived,
            "killed_mutants": killed, "survived_mutants": survived, "mutant_scoring_errors": errors,
            "mutation_score": killed / (killed + survived) if killed + survived else 0,
            "invalid_details": invalid,
        }
        print(f"{arm}: valid={len(valid)}/40, mutants killed={killed}/{killed + survived}, errors={errors}", flush=True)
    (RESULT / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def score_mutants(suite: Path, mutants: list[dict], env: dict) -> tuple[list[dict], int, int, int]:
    """Port RAITG v5 scorer semantics, preserving UTF-8 mutant text on Windows."""
    import re
    def run():
        return subprocess.run([sys.executable, "-m", "pytest", "--tb=no", "-q", "--no-header",
                               str(suite), "-p", "no:cacheprovider"], cwd=APPS, env=env,
                              capture_output=True, text=True, timeout=45)
    def failures(output: str) -> set[str]:
        return {m.group(1) for line in output.splitlines() if (m := re.match(r"(?:FAILED|ERROR)\s+(\S+)", line))}
    originals = {name: (APPS / name).read_bytes() for name in {m["file"] for m in mutants}}
    baseline = run()
    baseline_failures = failures(baseline.stdout)
    if baseline.returncode not in (0, 1, 5):
        raise RuntimeError(f"Pristine suite collection failed with exit {baseline.returncode}: {baseline.stdout[-1200:]} {baseline.stderr[-1200:]}")
    rows, killed, survived, errors = [], 0, 0, 0
    try:
        for mutant in mutants:
            path = APPS / mutant["file"]
            try:
                path.write_text(mutant["mutated_src"], encoding="utf-8")
                result = run()
                new_failures = failures(result.stdout) - baseline_failures
                is_killed = bool(new_failures) or (result.returncode not in (0, 5)
                    and not baseline_failures and result.returncode != baseline.returncode)
                if "no tests ran" in result.stdout.lower() and result.returncode not in (0, 5) \
                        and result.returncode != baseline.returncode:
                    is_killed = True
                rows.append({"mutant_id": mutant["id"], "operator": mutant["operator"],
                             "file": mutant["file"], "line": mutant["lineno"],
                             "killed": "1" if is_killed else "0",
                             "failing_tests": ";".join(sorted(new_failures))[:10000]})
                killed += int(is_killed)
                survived += int(not is_killed)
            except subprocess.TimeoutExpired:
                rows.append({"mutant_id": mutant["id"], "operator": mutant["operator"],
                             "file": mutant["file"], "line": mutant["lineno"],
                             "killed": "1", "failing_tests": "TIMEOUT"})
                killed += 1
            except Exception as exc:
                rows.append({"mutant_id": mutant["id"], "operator": mutant["operator"],
                             "file": mutant["file"], "line": mutant["lineno"],
                             "killed": "N/A", "failing_tests": f"{type(exc).__name__}:{exc}"[:1000]})
                errors += 1
            finally:
                path.write_bytes(originals[mutant["file"]])
            if len(rows) % 20 == 0 or len(rows) == len(mutants):
                print(f"  mutant scoring {len(rows)}/{len(mutants)} killed={killed} survived={survived} errors={errors}", flush=True)
    finally:
        for name, source in originals.items():
            (APPS / name).write_bytes(source)
    return rows, killed, survived, errors


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("generate", "score"))
    args = parser.parse_args()
    RESULT.mkdir(parents=True, exist_ok=True)
    requirements, mutants, provenance = get_inputs()
    (RESULT / "sample-manifest.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    if args.mode == "generate":
        generate(requirements, provenance)
    else:
        score(requirements, mutants, provenance)


if __name__ == "__main__":
    main()
