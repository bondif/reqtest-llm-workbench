"""Fetch and integrity-check pinned Q-REST-at HealthWatcher artifacts."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "44bfd2526c1d2affac0afb9fe41b52ebcf94583d"
REPO = "Q-REST-at/Q-REST-at"
BASE = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/"
CACHE = ROOT / "data/cache/qrest-trace-link"
DATASET = "HealthWatcher"
BASELINE_ROOT = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_HW/2025-05-24/00_18_27"


def fetch(path):
    request = urllib.request.Request(BASE + path, headers={"User-Agent": "ReqTest-research-evaluation"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    except Exception as exc:
        raise RuntimeError(f"Could not fetch pinned upstream artifact {path}: {exc}") from exc


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    artifacts = ["LICENSE", "prompts/system/list/default.txt", "prompts/user/list/default.txt",
                 "prompts/system/list/PT6.txt", "prompts/user/list/PT6.txt"]
    for i in range(1, 11):
        sample = f"{i:02d}"
        artifacts.extend(f"data/{DATASET}/{sample}/{name}" for name in ("RE.csv", "ST.csv", "mapping.csv"))
        artifacts.append(f"{BASELINE_ROOT}/{sample}/res.json")
    files = {}
    for rel in artifacts:
        payload = fetch(rel)
        path = CACHE / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        files[rel] = {"size_bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}

    samples = {}
    for i in range(1, 11):
        sample = f"{i:02d}"
        base = CACHE / f"data/{DATASET}/{sample}"
        reqs = {r["ID"].strip() for r in read_csv(base / "RE.csv")}
        tests = {r["ID"].strip() for r in read_csv(base / "ST.csv")}
        mappings = read_csv(base / "mapping.csv")
        req_field = "Req ID" if mappings and "Req ID" in mappings[0] else "Req IDs"
        gold = set()
        for row in mappings:
            req = row.get(req_field, "").strip()
            tests_value = row.get("Test ID", "").strip()
            if req and tests_value:
                gold.update((req, tid.strip()) for tid in tests_value.split(",") if tid.strip())
        rel = f"{BASELINE_ROOT}/{sample}/res.json"
        baseline = json.loads((CACHE / rel).read_text(encoding="utf-8"))
        predicted = baseline.get("data", {}).get("links", {})
        if not reqs or not tests or set(predicted) != reqs:
            raise SystemExit(f"Sample {sample}: empty input or published requirement IDs differ ({len(reqs)} reqs, {len(tests)} tests)")
        candidates = {(r, t) for r in reqs for t in tests}
        if not gold <= candidates:
            raise SystemExit(f"Sample {sample}: gold mapping references unknown requirement/test IDs")
        if any(t not in tests for links in predicted.values() for t in links):
            raise SystemExit(f"Sample {sample}: published prediction references unknown test IDs")
        samples[sample] = {"requirements": len(reqs), "tests": len(tests), "pair_count": len(candidates),
                           "gold_links": len(gold), "published_baseline_links": sum(map(len, predicted.values())),
                           "baseline_model": "Mistral-7B-Instruct-v0.2 full-precision PT6 (MIS_NONE_HW)"}
    manifest = {"dataset": DATASET, "source_repository": REPO, "source_commit": COMMIT,
                "baseline_root": BASELINE_ROOT,
                "data_root": f"data/{DATASET} (ten official random samples; variable requirement/test counts)",
                "cache_only_no_redistribution": True, "samples": samples, "files": files}
    path = CACHE / "healthwatcher-manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"manifest": str(path), "samples": len(samples),
                      "requirements": sum(x["requirements"] for x in samples.values()),
                      "pairs": sum(x["pair_count"] for x in samples.values()),
                      "gold_links": sum(x["gold_links"] for x in samples.values())}, indent=2))


if __name__ == "__main__":
    main()
