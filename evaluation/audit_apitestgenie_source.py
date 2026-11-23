#!/usr/bin/env python3
"""Verify the pinned APITestGenie replication-package source audit.

Clone the public repository at the commit below into
data/cache/apitestgenie-audit before running. The audit is read-only and makes
no inference/API calls.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "data" / "cache" / "apitestgenie-audit"
OUT = ROOT / "results" / "apitestgenie-source-audit.json"
COMMIT = "9204e88ed3378a441b656b56686bd8c4c003889c"
EXPECTED = {
    "README.md": "b48f407b14a7661aafc6c518de7b436a611fc31c0db06467f2a4abaf0df40dad",
    "src/main.py": "b26fa177889665d21079f3ed126c74424d6be066dace717d0a9cc3bc700a8036",
    "src/generate.py": "2421c05f0c4d847a254eb1685db2e563cc65af43985142b01bf0dfefa54c8af5",
    "src/utils.py": "2fbf61c32f7a71fb1d15dc8ed8148c5ab411fc2bfea824a90fb2bb6f2623af84",
    "src/execute.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "Dockerfile": "37ec08f903d116a204caac04ec560c7fa3240126482a7e16e869d8e81eb216cb",
    "compose.yaml": "4807ea4d08adbacd4accfc1f9d80909848bbdce037bb9e8eb2d19d7d3dc0a7c6",
    "package.json": "33db0a8f4c0b7f9b362095b42d31eb8c9a2332db4b16825ed2ec9bc354e114a2",
    "requirements.txt": "36d8cdd772f5007267a05a68d000870453aa66ca9011b1f129946aece3a6ec69",
}


def main() -> None:
    if not (REPO / ".git").exists():
        raise SystemExit(
            "Pinned source not found. Run: git clone --filter=blob:none "
            "https://github.com/Andrepereira2001/ApiTestGenie.git "
            "data/cache/apitestgenie-audit; then checkout " + COMMIT
        )
    actual_commit = subprocess.check_output(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual_commit != COMMIT:
        raise SystemExit(f"Wrong source revision: expected {COMMIT}, found {actual_commit}")
    hashes = {
        rel: hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
        for rel in EXPECTED
    }
    if hashes != EXPECTED:
        raise SystemExit(f"Pinned source hash mismatch: {hashes}")

    main_source = (REPO / "src/main.py").read_text(encoding="utf-8")
    gen_source = (REPO / "src/generate.py").read_text(encoding="utf-8")
    utils_source = (REPO / "src/utils.py").read_text(encoding="utf-8")
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    dockerfile = (REPO / "Dockerfile").read_text(encoding="utf-8")
    facts = {
        "hardcoded_example_apis": "PETSHOP = {" in main_source and "CATFACT = {" in main_source,
        "live_api_spec_fetch": "fetch_json(config[\"api\"])" in main_source,
        "fixed_gpt4o": 'model="gpt-4o"' in gen_source,
        "openai_env_key": "OPENAI_API_KEY" in main_source,
        "no_retrieval_component_in_generator_source": "RAG" not in gen_source and "retriev" not in gen_source.lower(),
        "file_writes_overwrite": "open(filepath, 'w'" in utils_source,
        "docker_compose_setup_documented": "docker-compose" in readme,
        "node_stage_runs_npm_test": 'CMD ["npm", "test"]' in dockerfile,
        "src_execute_is_empty": (REPO / "src/execute.py").stat().st_size == 0,
    }
    expected_facts = {key: True for key in facts}
    if facts != expected_facts:
        raise SystemExit(f"Pinned-source behavior differed from audited claims: {facts}")

    result = {
        "repository": "https://github.com/Andrepereira2001/ApiTestGenie",
        "commit": COMMIT,
        "license": "GPL-3.0",
        "sha256": hashes,
        "source_findings": facts,
        "paper_reported": {
            "api_count": 10,
            "requirement_count": 25,
            "generation_attempts": 75,
            "valid_attempt_fraction": 0.693,
            "requirements_with_valid_within_three_attempts": 0.886,
            "workshop_participants": 15,
            "survey_responses": 11,
        },
        "limits": [
            "Source review covers only the public replication package, not the full industrial system.",
            "ReqTest comparison covers two public API examples and one generation per arm/case.",
            "Do not infer absent features from this replication package for the full APITestGenie system.",
        ],
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"commit": COMMIT, "hashes_verified": True, "source_findings": facts}, indent=2))


if __name__ == "__main__":
    main()
