"""Create a randomized, stratified, blinded human-review packet for RAITG v5."""
from __future__ import annotations

import json
import random
from pathlib import Path

from reqtest.human import export_blinded

ROOT = Path(__file__).resolve().parents[1]
RAITG = ROOT / "data/cache/TestCaseGen_Research"
RESULT = ROOT / "results/raitg-four-service-120b"
PACKET = RESULT / "human-review"
SAMPLE_PER_SERVICE = 20
SEED = 20261011
SERVICES = ("httpbin", "fastapi-restful", "flaskr", "fastapi-task-manager")
CONDITIONS = (
    ("reqtest_traceable_120b", RESULT / "generated/reqtest_traceable"),
    ("raitg_published_full", None),
)


def requirement_context(req: dict) -> str:
    fields = (
        "title", "statement", "preconditions", "triggers", "expected_outcomes",
        "error_pathways", "target_endpoint_or_screen",
    )
    return "\n".join(
        f"{name}: {json.dumps(req.get(name), ensure_ascii=False)}"
        for name in fields if req.get(name) not in (None, "", [], {})
    )


def read_method_source(condition: str, app: str, req: dict) -> str:
    req_id = req["id"]
    if condition == "reqtest_traceable_120b":
        source_path = RESULT / "generated/reqtest_traceable" / app / f"{req_id}.py"
        if not source_path.exists():
            return "# No generated source was available for this item."
        return source_path.read_text(encoding="utf-8")

    cond_dir = "full"
    artifact_path = RAITG / "results_v5/runs/seed1" / cond_dir / f"{cond_dir}_{req_id}.json"
    if not artifact_path.exists():
        return "# Published artifact was unavailable for this item."
    doc = json.loads(artifact_path.read_text(encoding="utf-8")).get("doc", {})
    tests = doc.get("tests", [])
    source_parts = [
        test.get("executable", "") for test in tests
        if isinstance(test, dict) and isinstance(test.get("executable", ""), str)
    ]
    source = "\n\n".join(part for part in source_parts if part.strip())
    return source or "# The published artifact contained no executable test source."


def prepare() -> int:
    rows = json.loads((RAITG / "datasets/combined.json").read_text(encoding="utf-8"))
    manifest_path = PACKET / "private/sample-manifest.json"
    if manifest_path.exists() or (PACKET / "annotation.csv").exists():
        raise SystemExit("Review packet already exists; refusing to overwrite its frozen sample or key.")

    rng = random.Random(SEED)
    sampled: dict[str, list[dict]] = {}
    for service in SERVICES:
        candidates = [row for row in rows if row["target_app"] == service]
        if len(candidates) < SAMPLE_PER_SERVICE:
            raise RuntimeError(f"Not enough requirements for {service}: {len(candidates)}")
        sampled[service] = sorted(rng.sample(candidates, SAMPLE_PER_SERVICE), key=lambda row: row["id"])

    packets = []
    for condition, _ in CONDITIONS:
        entries = []
        for service in SERVICES:
            for req in sampled[service]:
                entries.append({
                    "id": req["id"],
                    "requirement": f"Service: {service}\n{requirement_context(req)}",
                    "raw_output": read_method_source(condition, service, req),
                    "reference_test": "",
                })
        packets.append((condition, entries))

    count = export_blinded(
        packets,
        PACKET / "annotation.csv",
        PACKET / "private/unblinding-key.csv",
        seed=SEED,
    )
    manifest = {
        "protocol": "evaluation/RAITG_HUMAN_REVIEW_PROTOCOL.md",
        "design": "Post-hoc blinded paired human review; exploratory, not confirmatory.",
        "selection_seed": SEED,
        "requirements_per_service": SAMPLE_PER_SERVICE,
        "requirements_total": SAMPLE_PER_SERVICE * len(SERVICES),
        "artifacts_total": count,
        "services": {service: [row["id"] for row in sampled[service]] for service in SERVICES},
        "conditions": [condition for condition, _ in CONDITIONS],
        "reviewer_blinding": "Condition and service mapping is in the private key; artifacts may stylistically reveal their source.",
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return count


if __name__ == "__main__":
    print(f"Prepared {prepare()} blinded review rows; keep the private key separate.")
