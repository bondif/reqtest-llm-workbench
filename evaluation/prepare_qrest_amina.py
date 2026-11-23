"""Fetch and validate the pinned, previously unused Q-REST-at AMINA artifacts.

Upstream dataset contents stay in the ignored local cache; only hashes/counts are reported.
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
CACHE = ROOT / "data/cache/qrest-trace-link"
DATASET = "AMINA"
BASELINE_ROOT = "out/RQ1_RQ2_full_PT6/out/MIS_NONE_AMINA/2025-05-24/00_14_26"


def fetch(path: str) -> bytes:
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "ReqTest-research-evaluation"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


def rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    artifacts = ["LICENSE", "prompts/system/list/PT6.txt"]
    for i in range(1, 11):
        sid = f"{i:02d}"
        artifacts.extend(f"data/{DATASET}/{sid}/{name}" for name in ("RE.csv", "ST.csv", "mapping.csv"))
        artifacts.append(f"{BASELINE_ROOT}/{sid}/res.json")
    hashes, samples = {}, {}
    for rel in artifacts:
        try:
            payload = fetch(rel)
        except Exception as exc:
            raise SystemExit(f"Could not retrieve pinned AMINA artifact {rel}: {type(exc).__name__}: {exc}") from exc
        target = CACHE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        hashes[rel] = {"size_bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}

    for i in range(1, 11):
        sid = f"{i:02d}"
        base = CACHE / f"data/{DATASET}/{sid}"
        req_rows, test_rows, map_rows = (rows(base / name) for name in ("RE.csv", "ST.csv", "mapping.csv"))
        reqs = {r["ID"].strip() for r in req_rows}
        tests = {r["ID"].strip() for r in test_rows}
        req_field = "Req ID" if map_rows and "Req ID" in map_rows[0] else "Req IDs"
        gold = set()
        for row in map_rows:
            req = row.get(req_field, "").strip()
            gold.update((req, t.strip()) for t in row.get("Test ID", "").split(",") if req and t.strip())
        rel = f"{BASELINE_ROOT}/{sid}/res.json"
        baseline = json.loads((CACHE / rel).read_text(encoding="utf-8"))
        links = baseline.get("data", {}).get("links", {})
        if not reqs or not tests or set(links) != reqs:
            raise SystemExit(f"AMINA sample {sid}: empty catalog or published baseline requirement IDs mismatch")
        universe = {(r, t) for r in reqs for t in tests}
        if not gold <= universe or any(t not in tests for values in links.values() for t in values):
            raise SystemExit(f"AMINA sample {sid}: gold/baseline contains out-of-catalog IDs")
        samples[sid] = {"requirements": len(reqs), "tests": len(tests), "pair_count": len(universe),
                        "gold_links": len(gold), "published_baseline_links": sum(map(len, links.values())),
                        "unique_requirement_texts": len({(r.get("Feature", ""), r.get("Description", "")) for r in req_rows})}
    manifest = {"dataset": DATASET, "source_repository": REPO, "source_commit": COMMIT,
                "data_root": "data/AMINA (ten official samples)", "cache_only_no_redistribution": True,
                "baseline_model": "Mistral-7B-Instruct-v0.2 full precision (published MIS_NONE_AMINA)",
                "samples": samples, "files": hashes}
    path = CACHE / "amina-manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"manifest": str(path), "samples": len(samples),
                      "requirements": sum(s["requirements"] for s in samples.values()),
                      "candidate_pairs": sum(s["pair_count"] for s in samples.values()),
                      "gold_links": sum(s["gold_links"] for s in samples.values())}, indent=2))


if __name__ == "__main__":
    main()
