"""Run frozen source variants and generated pytest files inside an offline container."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request

from reqtest.diagnostics import source_evidence, execution_evidence

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((HERE / "upstream-manifest.json").read_text(encoding="utf-8"))
BASE = CASES["base_url"]


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def application_source(case, mutant=None):
    source = HERE / "upstream" / case["service"] / "app.py"
    content = source.read_bytes()
    assert hashlib.sha256(content).hexdigest() == MANIFEST[case["service"]]["files"]["app.py"]["sha256"]
    text = content.decode("utf-8").replace("\r\n", "\n")
    if mutant:
        assert text.count(mutant["old"]) == 1, mutant["id"]
        text = text.replace(mutant["old"], mutant["new"], 1)
    return text


@contextmanager
def service(case, mutant, work):
    app_path = work / "app.py"
    app_path.write_text(application_source(case, mutant), encoding="utf-8")
    if case["service"] == "fastapi_items":
        command = [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000",
                   "--log-level", "critical", "--lifespan", "off"]
        schema_path = "/openapi.json"
    else:
        command = [sys.executable, "-c", "from app import app; app.run(host='127.0.0.1',port=8000,use_reloader=False)"]
        schema_path = "/swagger.json"
    with (work / "service.log").open("wb") as log:
        process = subprocess.Popen(command, cwd=work, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError("Service exited before readiness")
                try:
                    with urllib.request.urlopen(BASE + schema_path, timeout=0.25) as response:
                        schema = json.load(response)
                    break
                except (OSError, ValueError):
                    time.sleep(0.08)
            else:
                raise RuntimeError("Service readiness timeout")
            yield schema
        finally:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def capture_counts(record):
    counts = dict.fromkeys(("passed", "failed", "skipped", "error", "xfailed", "xpassed", "deselected"), 0)
    for report in record["reports"]:
        when, outcome = report["when"], report["outcome"]
        if when == "call":
            if report["wasxfail"]:
                counts["xpassed" if outcome == "passed" else "xfailed"] += 1
            else:
                counts[outcome] += 1
        elif outcome == "failed":
            counts["error"] += 1
        elif when == "setup" and outcome == "skipped":
            counts["skipped"] += 1
    return counts


def execute(case, source, mutant=None):
    static = source_evidence(source, case["id"])
    if not static["nonempty"] or not static["syntax_valid"]:
        return execution_evidence(static, None), None
    with tempfile.TemporaryDirectory(prefix="reqtest-execution-") as directory:
        work = Path(directory)
        test_source = work / "test_generated.py"
        test_source.write_text(source, encoding="utf-8")
        capture_path = work / "capture.json"
        env = os.environ.copy()
        env.update({"REQTEST_TEST_SOURCE": str(test_source), "REQTEST_CAPTURE_PATH": str(capture_path),
                    "PYTHONPATH": str(HERE), "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"})
        try:
            with service(case, mutant, work) as schema:
                try:
                    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "capture_plugin",
                                           "-p", "no:cacheprovider", str(test_source)], cwd=work, env=env,
                                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
                    output = done.stdout + done.stderr
                    capture = json.loads(capture_path.read_text(encoding="utf-8")) if capture_path.is_file() else None
                    counts = capture_counts(capture) if capture else None
                    evidence = execution_evidence(static, done.returncode, output, counts,
                                                  capture["executed_lines"] if capture else None)
                    if capture and any(x["assertion_failure"] and x["when"] == "call" for x in capture["reports"]):
                        if evidence["counts"] and evidence["counts"]["failed"]:
                            evidence.update(status="assertion_failure", assertion_failure=True)
                    evidence.update(returncode=done.returncode, output=output[-12000:], collected=capture.get("collected") if capture else None)
                    return evidence, schema
                except subprocess.TimeoutExpired:
                    return execution_evidence(static, None, timed_out=True), schema
        except RuntimeError as error:
            evidence = execution_evidence(static, None, service_error=True)
            evidence["error"] = str(error)
            evidence["service_log"] = (work / "service.log").read_text(encoding="utf-8", errors="replace")[-4000:]
            return evidence, None


def reference_source(case):
    return "import requests\nBASE = " + repr(BASE) + "\n\ndef test_reference():\n    " + case["reference"].replace("; ", "\n    ") + "\n"


def evaluate(case, source):
    static = source_evidence(source, case["id"])
    reference, schema = execute(case, source)
    outcomes = []
    if reference["strict_pass"]:
        for mutant in case["mutants"]:
            evidence, _ = execute(case, source, mutant)
            outcomes.append({"mutant_id": mutant["id"], **evidence})
    return {"case_id": case["id"], "service": case["service"], "static": static,
            "reference": reference, "mutants": outcomes, "listed_mutants": len(case["mutants"])}, schema


def calibrate(out):
    rows, schemas = [], {}
    for case in CASES["cases"]:
        row, schema = evaluate(case, reference_source(case))
        rows.append(row)
        if schema:
            schemas[case["service"]] = schema
        assert row["reference"]["strict_pass"] and row["reference"]["assertion_observed"], (case["id"], row["reference"])
        assert len(row["mutants"]) == len(case["mutants"])
        assert all(m["assertion_failure"] for m in row["mutants"]), (case["id"], row["mutants"])
        print(f"{case['id']} reference passed; {len(row['mutants'])} assertion kills", flush=True)
    atomic_json(out / "calibration.json", {"rows": rows, "schemas": schemas})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--generations", type=Path)
    p.add_argument("--worker", type=int, default=0)
    p.add_argument("--workers", type=int, default=1)
    args = p.parse_args()
    if args.calibrate:
        calibrate(args.out)
        return
    by_id = {x["id"]: x for x in CASES["cases"]}
    for path in sorted(args.generations.glob("*.json")):
        if int(hashlib.sha256(path.stem.encode()).hexdigest()[:8], 16) % args.workers != args.worker:
            continue
        target = args.out / path.name
        if target.is_file():
            continue
        record = json.loads(path.read_text(encoding="utf-8"))
        row, _ = evaluate(by_id[record["case_id"]], record["source"])
        row.update({k: record[k] for k in ("id", "strategy", "model", "wording", "repeat", "generation_status", "prompt_sha256")})
        row["source_sha256"] = hashlib.sha256(record["source"].encode()).hexdigest()
        atomic_json(target, row)
        print(record["id"], row["reference"]["status"], flush=True)


if __name__ == "__main__":
    main()
