"""Check that a RESTestBench FastAPI source mutation reaches the host server.

The default check uses requirement 6's first mutation, which changes the item
PUT response status to 400. It always restores the source and restarts the
service in a finally block.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path


def _wsl_path(path: Path) -> str:
    resolved = path.resolve()
    if not resolved.drive:
        return resolved.as_posix()
    return f"/mnt/{resolved.drive[0].lower()}{resolved.as_posix()[2:]}"


def _reset_service(script: Path) -> None:
    subprocess.run(
        ["wsl.exe", "-d", "Debian", "--", "bash", _wsl_path(script)],
        check=True,
    )


def _put_responses(base_url: str) -> dict[str, object]:
    with urllib.request.urlopen(base_url.rstrip("/") + "/api/v1/openapi.json", timeout=10) as response:
        document = json.load(response)
    return document["paths"]["/api/v1/items/{id}"]["put"]["responses"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("restestbench", type=Path, help="Path to the pinned RESTestBench checkout")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    checkout = args.restestbench.resolve()
    service_dir = checkout / "services" / "fastapi"
    source = service_dir / "working" / "backend" / "app" / "api" / "routes" / "items.py"
    requirement = json.loads((checkout / "data" / "requirements" / "fastapi" / "requirement_6.json").read_text(encoding="utf-8"))
    mutation = requirement["mutants"][0]
    if mutation["file"] != "backend/app/api/routes/items.py" or "status_code=400" not in mutation["mutated"]:
        raise RuntimeError("Pinned requirement 6 mutation no longer matches this smoke-check protocol")

    pristine = source.read_text(encoding="utf-8")
    original = mutation["original"]
    mutated = mutation["mutated"]
    if pristine.count(original) != 1:
        raise RuntimeError("Expected exactly one pristine mutation anchor")
    try:
        source.write_text(pristine.replace(original, mutated, 1), encoding="utf-8")
        _reset_service(service_dir / "reset.sh")
        mutated_responses = _put_responses(args.base_url)
        if "400" not in mutated_responses:
            raise AssertionError(f"Mutated server did not expose HTTP 400: {sorted(mutated_responses)}")
        print(f"mutated_service_responses={sorted(mutated_responses)}")
    finally:
        current = source.read_text(encoding="utf-8")
        if mutated in current:
            source.write_text(current.replace(mutated, original, 1), encoding="utf-8")
        _reset_service(service_dir / "reset.sh")

    pristine_responses = _put_responses(args.base_url)
    if "200" not in pristine_responses or "400" in pristine_responses:
        raise AssertionError(f"Pristine service was not restored: {sorted(pristine_responses)}")
    print(f"pristine_service_responses={sorted(pristine_responses)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
