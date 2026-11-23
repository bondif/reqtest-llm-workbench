"""Report the pinned local compiler/runtime and unique submission build status.

Run this script under WSL Debian after either evaluation runner has compiled the
submission corpus. It reads only the local cache, source hashes, and build markers.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "testcase-eval"
WORK = Path("/tmp/reqtest-testcase-eval")


def version(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True, timeout=10, check=False)
    return (result.stdout + result.stderr).strip().splitlines()[0]


def main() -> None:
    data = json.loads((OUT / "local-inputs.json").read_text(encoding="utf-8"))
    summary = defaultdict(Counter)
    for record in data["submissions"]:
        path = WORK / str(record["submission_id"]) / ".reqtest-source-sha256"
        expected = hashlib.sha256(record["source"].encode("utf-8")).hexdigest()
        status = "compiled" if path.exists() and path.read_text(encoding="ascii").strip() == expected else "compile-error-or-unavailable"
        summary[record["kind"]][f"{record['language']}|{status}"] += 1
    result = {
        "toolchain": {
            "gcc": version(["g++", "--version"]),
            "java": version(["java", "-version"]),
            "python": version(["python3", "--version"]),
            "bubblewrap": version(["bwrap", "--version"]),
        },
        "unique_submission_build_status": {kind: dict(counts) for kind, counts in summary.items()},
        "n_unique_submissions": len(data["submissions"]),
        "submission_source_set_sha256": hashlib.sha256((OUT / "local-inputs.json").read_bytes()).hexdigest(),
    }
    path = OUT / "environment-summary.json"
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
