"""Collect mutant-blind baseline diagnostics for the frozen repair follow-up."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results/raitg-qwen38-sensitivity"
OUT = ROOT / "results/raitg-qwen38-repair-exploratory"
FOUR = ROOT / "results/raitg-four-app-comparison"
APPS = {"httpbin": "sut1_httpbin", "flaskr": "sut3_flaskr"}


def main() -> None:
    summary = json.loads((BASE / "summary.json").read_text(encoding="utf-8"))
    requirements = json.loads((ROOT / "data/cache/TestCaseGen_Research/datasets/combined.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for app, sut in APPS.items():
        app_path = FOUR / "suts" / sut
        harness = FOUR / "official-harness" / sut
        suite = OUT / "diagnostics-suite" / app
        suite.mkdir(parents=True, exist_ok=True)
        for name in ("conftest.py", "app.py", "_pristine_players.db"):
            if (harness / name).exists():
                shutil.copy2(harness / name, suite / name)
        valid = set(summary["arms"]["reqtest_traceable"][app]["valid_requirement_ids"])
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join((str(ROOT), str(app_path), str(harness),
                                              str(ROOT / ".venv/lib/python3.11/site-packages")))
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        env["RAITG_SUT_PATH"] = str(app_path)
        for req in (r for r in requirements if r["target_app"] == app):
            rid = req["id"]
            source = BASE / "generated/reqtest_traceable" / app / f"{rid}.py"
            audit = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
            record = {"app": app, "requirement_id": rid, "requirement": req["statement"],
                      "original_source": str(source), "generation_status": audit["status"],
                      "previously_valid": rid in valid}
            if rid in valid or audit["status"] != "complete":
                records.append(record)
                continue
            test_path = suite / f"test_{rid.lower()}.py"
            shutil.copy2(source, test_path)
            try:
                result = subprocess.run([sys.executable, "-m", "pytest", str(test_path), "-q", "--tb=short"],
                                        cwd=app_path, env=env, capture_output=True, text=True, timeout=60)
                record["baseline_returncode"] = result.returncode
                record["baseline_diagnostic"] = (result.stdout + result.stderr)[-12000:]
                record["repeat_passed"] = result.returncode == 0
            except subprocess.TimeoutExpired as exc:
                record["baseline_returncode"] = "timeout"
                record["baseline_diagnostic"] = str(exc)
                record["repeat_passed"] = False
            records.append(record)
            print(f"{app} {rid} rc={record['baseline_returncode']}", flush=True)
    (OUT / "baseline-diagnostics.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"saved {len(records)} requirements")


if __name__ == "__main__":
    main()
