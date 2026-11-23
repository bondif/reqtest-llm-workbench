"""Smoke-check the four public RAITG SUT harnesses before any inference."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/raitg-four-app-comparison"
HARNESS = RESULT / "official-harness"
SMOKE = RESULT / "smoke-tests"

TESTS = {
    "sut1_httpbin": """import requests
def test_smoke_httpbin():
    response = requests.get('http://127.0.0.1:8000/get', timeout=3)
    assert response.status_code == 200
""",
    "sut2_fastapi_restful": """import requests
def test_smoke_fastapi_restful():
    response = requests.get('http://127.0.0.1:8000/health/', timeout=3)
    assert response.status_code == 200
""",
    "sut3_flaskr": """import requests
def test_smoke_flaskr():
    response = requests.get('http://127.0.0.1:8000/hello', timeout=3)
    assert response.status_code == 200
""",
    "sut4_fastapi_task_manager": """import requests
def test_smoke_task_manager():
    response = requests.get('http://127.0.0.1:8000/', timeout=3)
    assert response.status_code == 200
""",
}


def main():
    if not HARNESS.exists():
        raise SystemExit("Run evaluation/prepare_raitg_four_app_harness.py first")
    subprocess.run([sys.executable, str(ROOT / "evaluation/prepare_reqtest_four_app_bridge.py")],
                   cwd=ROOT, check=True)
    if SMOKE.exists():
        shutil.rmtree(SMOKE)
    results = {}
    for sut, code in TESTS.items():
        directory = SMOKE / sut
        directory.mkdir(parents=True)
        for source in (HARNESS / sut).iterdir():
            if source.is_file() and source.name in {"conftest.py", "app.py", "_pristine_players.db"}:
                shutil.copy2(source, directory / source.name)
        (directory / "test_smoke.py").write_text(code, encoding="utf-8")
        environment = os.environ.copy()
        environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        result = subprocess.run([sys.executable, "-m", "pytest", str(directory), "-q", "--tb=short"],
                                cwd=ROOT, env=environment, capture_output=True, text=True, timeout=45)
        results[sut] = {"returncode": result.returncode, "stdout": result.stdout[-2500:],
                        "stderr": result.stderr[-1500:]}
        print(f"{sut}: {'PASS' if result.returncode == 0 else 'FAIL'}", flush=True)
        if result.returncode:
            print(result.stdout[-1200:])
            print(result.stderr[-800:])
    (RESULT / "harness-smoke.json").write_text(__import__("json").dumps(results, indent=2), encoding="utf-8")
    if any(result["returncode"] for result in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
