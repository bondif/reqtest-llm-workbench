"""Fetch and integrity-check the pinned Q-REST-at Mozilla trace-link artifacts.

Upstream research data stay under ignored data/cache/ and are not redistributed.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "44bfd2526c1d2affac0afb9fe41b52ebcf94583d"
REPO = "Q-REST-at/Q-REST-at"
BASE = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/"
CACHE = ROOT / "data" / "cache" / "qrest-trace-link"
SAMPLE_ROOT = "data/Mozilla"
BASELINE_ROOT = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_MOZILLA/2025-05-24/15_37_15"
ARTIFACTS = [
    "LICENSE",
    "prompts/system/list/PT6.txt",
    "prompts/user/list/PT6.txt",
    "prompts/system/list/default.txt",
    "prompts/user/list/default.txt",
]
for i in range(1, 11):
    sample = f"{i:02d}"
    ARTIFACTS.extend(f"{SAMPLE_ROOT}/{sample}/{name}" for name in ("RE.csv", "ST.csv", "mapping.csv"))
    ARTIFACTS.append(f"{BASELINE_ROOT}/{sample}/res.json")


def download(path: str) -> bytes:
    request = urllib.request.Request(BASE + path, headers={"User-Agent": "ReqTest-research-evaluation"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    except Exception as exc:
        raise RuntimeError(f"Could not fetch pinned upstream artifact {path}: {exc}") from exc


def csv_ids(data: bytes, field: str) -> set[str]:
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    return {row[field].strip() for row in rows}


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    files = {}
    for rel in ARTIFACTS:
        payload = download(rel)
        target = CACHE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        files[rel] = {"size_bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}

    samples = {}
    for i in range(1, 11):
        sample = f"{i:02d}"
        prefix = f"{SAMPLE_ROOT}/{sample}"
        reqs = csv_ids((CACHE / prefix / "RE.csv").read_bytes(), "ID")
        tests = csv_ids((CACHE / prefix / "ST.csv").read_bytes(), "ID")
        mappings = list(csv.DictReader(io.StringIO((CACHE / prefix / "mapping.csv").read_text(encoding="utf-8-sig"))))
        gold = {(r["Req ID"].strip(), r["Test ID"].strip()) for r in mappings if r["Test ID"].strip()}
        baseline_path = f"{BASELINE_ROOT}/{sample}/res.json"
        baseline = json.loads((CACHE / baseline_path).read_text(encoding="utf-8"))
        predictions = baseline.get("data", {}).get("links", {})
        if len(reqs) != 25 or not tests:
            raise SystemExit(f"Sample {sample} expected 25 requirements and a nonempty test catalogue; got {len(reqs)}/{len(tests)}")
        if not gold <= {(r, t) for r in reqs for t in tests}:
            raise SystemExit(f"Sample {sample} mapping references unknown requirement/test IDs")
        if set(predictions) != reqs:
            raise SystemExit(f"Sample {sample} published baseline requirement IDs differ from RE.csv")
        if any(t not in tests for links in predictions.values() for t in links):
            raise SystemExit(f"Sample {sample} published baseline contains unknown test IDs")
        samples[sample] = {
            "requirements": len(reqs), "tests": len(tests), "pair_count": len(reqs) * len(tests),
            "gold_links": len(gold),
            "published_baseline_model": "Mistral-7B-Instruct-v0.2 (full precision; Q-REST-at MIS_NONE)",
            "published_baseline_links": sum(len(v) for v in predictions.values()),
        }

    manifest = {
        "source_repository": REPO,
        "source_commit": COMMIT,
        "data_root": "data/Mozilla (ten upstream random samples, 25 requirements and variable-size test catalogues)",
        "cache_only_no_redistribution": True,
        "samples": samples,
        "files": files,
    }
    path = CACHE / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"manifest": str(path), "sample_count": len(samples),
                      "requirements": sum(s["requirements"] for s in samples.values()),
                      "pairs": sum(s["pair_count"] for s in samples.values()),
                      "gold_links": sum(s["gold_links"] for s in samples.values())}, indent=2))


if __name__ == "__main__":
    main()
