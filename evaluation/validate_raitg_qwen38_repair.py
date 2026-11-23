"""Select only statically accepted repairs that pass the unmodified service."""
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
    diagnostics = json.loads((OUT / "baseline-diagnostics.json").read_text(encoding="utf-8"))
    corrected_baseline = json.loads((BASE / "summary.json").read_text(encoding="utf-8"))
    outcomes = []
    for app, sut in APPS.items():
        valid_original_ids = set(corrected_baseline["arms"]["reqtest_traceable"][app]["valid_requirement_ids"])
        app_path = FOUR / "suts" / sut
        harness = FOUR / "official-harness" / sut
        suite = OUT / "validation-suite" / app
        suite.mkdir(parents=True, exist_ok=True)
        for name in ("conftest.py", "app.py", "_pristine_players.db"):
            if (harness / name).exists():
                shutil.copy2(harness / name, suite / name)
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join((str(ROOT), str(app_path), str(harness),
                                              str(ROOT / ".venv/lib/python3.11/site-packages")))
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        env["RAITG_SUT_PATH"] = str(app_path)
        for record in (r for r in diagnostics if r["app"] == app):
            rid = record["requirement_id"]
            original = BASE / "generated/reqtest_traceable" / app / f"{rid}.py"
            portfolio = OUT / "generated/reqtest_traceable" / app / f"{rid}.py"
            candidate = OUT / "candidates" / app / f"{rid}.py"
            audit_path = OUT / "audits" / app / f"{rid}.json"
            portfolio.parent.mkdir(parents=True, exist_ok=True)
            decision = {"app": app, "requirement_id": rid, "selection": "original"}
            if rid in valid_original_ids:
                decision["reason"] = "original passes corrected unmodified-service harness"
            elif audit_path.exists():
                audit = json.loads(audit_path.read_text(encoding="utf-8"))
                if audit.get("status") == "complete" and not audit.get("candidate_rejected") and candidate.exists():
                    test_path = suite / f"test_{rid.lower()}.py"
                    shutil.copy2(candidate, test_path)
                    try:
                        run = subprocess.run([sys.executable, "-m", "pytest", str(test_path), "-q", "--tb=short"],
                                             cwd=app_path, env=env, capture_output=True, text=True, timeout=60)
                        decision["candidate_returncode"] = run.returncode
                        decision["candidate_diagnostic"] = (run.stdout + run.stderr)[-12000:]
                        if run.returncode == 0:
                            decision["selection"] = "repaired"
                    except subprocess.TimeoutExpired:
                        decision["candidate_returncode"] = "timeout"
            shutil.copy2(candidate if decision["selection"] == "repaired" else original, portfolio)
            outcomes.append(decision)
            if "candidate_returncode" in decision:
                print(f"{app} {rid}: {decision['selection']} rc={decision['candidate_returncode']}", flush=True)
    (OUT / "candidate-validation.json").write_text(json.dumps(outcomes, indent=2), encoding="utf-8")
    print(f"selected {sum(o['selection'] == 'repaired' for o in outcomes)} repaired tests of {len(outcomes)} requirements")


if __name__ == "__main__":
    main()
