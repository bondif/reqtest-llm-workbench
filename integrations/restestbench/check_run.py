"""Fail-closed validation for RESTestBench output folders.

RESTestBench may return exit status zero after skipping a service. Run this
standard-library-only gate on each tool's output directory before analyzing a
benchmark result.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ARTIFACTS = {
    "generate": "generation_manifest.json",
    "execute": "execution_results.json",
    "evaluate": "evaluation_results.json",
}


def validate_run(run_dir: Path, services: list[str], phases: list[str]) -> list[str]:
    """Return validation errors; a successful process exit alone is insufficient."""
    errors: list[str] = []
    for service in services:
        service_dir = run_dir / service
        if not service_dir.is_dir():
            errors.append(f"{service}: missing output directory {service_dir}")
            continue
        documents: dict[str, dict] = {}
        for phase in phases:
            artifact = service_dir / ARTIFACTS[phase]
            if not artifact.is_file():
                errors.append(f"{service}: missing {ARTIFACTS[phase]}")
                continue
            try:
                payload = json.loads(artifact.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"{service}: invalid {ARTIFACTS[phase]}: {exc}")
                continue
            if not isinstance(payload, dict):
                errors.append(f"{service}: {ARTIFACTS[phase]} must contain a JSON object")
                continue
            documents[phase] = payload

        if "generate" in documents:
            tests = documents["generate"].get("tests")
            if not isinstance(tests, list) or not tests:
                errors.append(f"{service}: generation manifest contains no tests")
        if "execute" in documents:
            results = documents["execute"].get("results")
            total = documents["execute"].get("total_executions")
            if not isinstance(results, list) or not results or not isinstance(total, int) or total <= 0:
                errors.append(f"{service}: execution results contain no completed executions")
        if "evaluate" in documents:
            summary = documents["evaluate"].get("summary")
            requirements = documents["evaluate"].get("requirements")
            if not isinstance(summary, dict) or not isinstance(requirements, list) or not requirements:
                errors.append(f"{service}: evaluation results contain no scored requirements")
            elif summary.get("total_requirements", 0) <= 0 or summary.get("total_tests", 0) <= 0:
                errors.append(f"{service}: evaluation summary reports no requirements or tests")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="Tool output directory containing one subdirectory per service")
    parser.add_argument("--services", nargs="+", required=True, help="Service names expected in this run")
    parser.add_argument(
        "--phases", nargs="+", choices=tuple(ARTIFACTS), default=list(ARTIFACTS),
        help="Phases expected to have completed (default: generate execute evaluate)",
    )
    args = parser.parse_args(argv)
    errors = validate_run(args.run_dir, args.services, args.phases)
    if errors:
        print("RESTestBench run rejected:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"RESTestBench run verified: {args.run_dir} ({', '.join(args.services)}; {', '.join(args.phases)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
