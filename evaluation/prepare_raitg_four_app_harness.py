"""Prepare the public RAITG v5 four-service SUTs and official pytest shims."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAITG = ROOT / "data/cache/TestCaseGen_Research"
REPO = RAITG / "repo"
RESULT = ROOT / "results/raitg-four-app-comparison"
SUTS = RESULT / "suts"
HARNESS = RESULT / "official-harness"
BUILDER = RAITG / "scoring_v2/extract_and_build.py"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_builder():
    spec = importlib.util.spec_from_file_location("raitg_extract_and_build", BUILDER)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main():
    req_path = RAITG / "datasets/combined.json"
    all_reqs = json.loads(req_path.read_text(encoding="utf-8"))
    builder = load_builder()
    if SUTS.exists():
        shutil.rmtree(SUTS)
    if HARNESS.exists():
        shutil.rmtree(HARNESS)
    SUTS.mkdir(parents=True)
    HARNESS.mkdir(parents=True)
    mapping = {
        "sut1_httpbin": "httpbin",
        "sut2_fastapi_restful": "fastapi-restful",
        "sut3_flaskr": "flaskr",
        "sut4_fastapi_task_manager": "fastapi-task-manager",
    }
    builder.O = SUTS
    source_manifest = {}
    requirement_manifest = {}
    mutant_manifest = {}
    for sut_name, source_name in mapping.items():
        source = REPO / source_name
        target = SUTS / sut_name
        shutil.copytree(source, target)
        if sut_name == "sut2_fastapi_restful":
            (target / "storage").mkdir(exist_ok=True)
            env = __import__("os").environ.copy()
            env["DATABASE_URL"] = "sqlite+aiosqlite:///./storage/players-sqlite3.db"
            subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"],
                           cwd=target, env=env, check=True, capture_output=True, text=True)
            shutil.copy2(target / "storage/players-sqlite3.db", target / "players-sqlite3.db")
        harness = HARNESS / sut_name
        builder.build_harness_dir(harness, sut_name)
        app_requirements = [r for r in all_reqs if r["target_app"] == source_name]
        requirement_manifest[source_name] = [r["id"] for r in app_requirements]
        mutant_path = RAITG / "mutants_frozen" / {
            "sut1_httpbin": "sut1_mutants.json",
            "sut2_fastapi_restful": "sut2_mutants.json",
            "sut3_flaskr": "sut3_mutants.json",
            "sut4_fastapi_task_manager": "sut4_mutants.json",
        }[sut_name]
        mutants = json.loads(mutant_path.read_text(encoding="utf-8"))
        mutant_manifest[source_name] = {
            "file": str(mutant_path.relative_to(ROOT)),
            "sha256": digest(mutant_path),
            "count": len(mutants),
            "source_file_sha256": {m["file"]: digest(target / m["file"])
                                   for m in mutants if m["file"] not in source_manifest.get(source_name, {})},
        }
        source_manifest[source_name] = {m["file"]: digest(target / m["file"])
                                        for m in mutants if m["file"] not in source_manifest.get(source_name, {})}
    manifest = {
        "raitg_commit": __import__("subprocess").check_output(
            ["git", "-C", str(RAITG), "rev-parse", "HEAD"], text=True).strip(),
        "dataset_file": str(req_path.relative_to(ROOT)), "dataset_sha256": digest(req_path),
        "requirement_counts": {app: len(ids) for app, ids in requirement_manifest.items()},
        "requirement_ids": requirement_manifest,
        "mutant_counts": {app: item["count"] for app, item in mutant_manifest.items()},
        "mutant_manifests": mutant_manifest,
        "mutated_source_sha256": source_manifest,
        "test_harness": "RAITG scoring_v2/extract_and_build.py harness templates, copied with clean local SUT paths",
    }
    (RESULT / "sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"requirements": manifest["requirement_counts"],
                      "mutants": manifest["mutant_counts"],
                      "total_requirements": sum(manifest["requirement_counts"].values()),
                      "total_mutants": sum(manifest["mutant_counts"].values())}, indent=2))


if __name__ == "__main__":
    main()
