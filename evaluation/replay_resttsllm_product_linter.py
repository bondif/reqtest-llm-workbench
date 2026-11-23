#!/usr/bin/env python3
"""Replay the current static contract linter on five frozen ProductService samples."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from reqtest.api_contract import lint_generated_test
from run_resttsllm_product_repeats import REQUIREMENT, SPEC

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "results" / "reqtest-resttsllm-product-slice-20261012" / "replicates" / "temperature-0.2"
OUT = ROOT / "results" / "reqtest-resttsllm-product-slice-20261012" / "linter-static-replay.json"
BASE_URL = "http://127.0.0.1:5277"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    requirement = (REQUIREMENT + "\n\nAPI specification supplied by APITestGenie example "
                   "(Swagger/OpenAPI):\n" + json.dumps(spec))
    runs = {}
    for index in range(1, 6):
        test_path = RUNS / f"run-{index:02d}" / "test_reqtest_contract_products.py"
        source = test_path.read_text(encoding="utf-8")
        runs[f"run-{index:02d}"] = {
            "test_sha256": sha256(test_path),
            "findings": lint_generated_test(requirement, source, expected_api_base_url=BASE_URL),
        }
    expected = {
        f"run-{index:02d}": (
            ["Generated request value for POST /api/categories field 'name' is provably at least 40 characters, "
             "exceeding OpenAPI maxLength 30."] if index == 4 else []
        ) for index in range(1, 6)
    }
    actual = {name: row["findings"] for name, row in runs.items()}
    if actual != expected:
        raise SystemExit("Frozen post-hoc linter replay changed unexpectedly:\n" + json.dumps(actual, indent=2))
    result = {
        "analysis": "post-hoc deterministic static-linter replay; no inference",
        "requirement_sha256": hashlib.sha256(requirement.encode("utf-8")).hexdigest(),
        "openapi_sha256": sha256(SPEC),
        "sample_count": len(runs),
        "runs": runs,
        "negative_boundary_case_preserved": {
            "test": "51-character product name with expected HTTP 400",
            "run": "run-03",
            "warning": False,
        },
        "interpretation": "One known invalid generation was detected on the same five post-hoc artifacts; this is not a prospective linter precision/recall estimate.",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT.relative_to(ROOT)), "findings_by_run": actual}, indent=2))


if __name__ == "__main__":
    main()
