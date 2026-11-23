"""Groq GPT-OSS AMINA trace-link arm with exact-span evidence gating."""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import ChatCompletions, InferenceError  # noqa: E402
from reqtest.trace_evidence import evidence_gate, parse_evidence_links  # noqa: E402

CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"
MODEL = "openai/gpt-oss-20b"
MAX_INCREMENT_USD = 0.75


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing; no inference was attempted.")
    manifest_path = CACHE / "amina-manifest.json"
    if not manifest_path.exists():
        raise SystemExit("Run evaluation/prepare_qrest_amina.py first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    total_ledger = ROOT / "results/groq-budget-total.json"
    ledger = json.loads(total_ledger.read_text(encoding="utf-8"))
    remaining = min(20.0, float(ledger["budget_limit_usd"])) - float(ledger["total_cost_usd"])
    if remaining < 1.0:
        raise SystemExit(f"Only ${remaining:.4f} remains under the shared $20 cap; protocol requires $1.00 reserve.")
    model_ledger = ROOT / "results/groq-budget-ledger-20b.json"
    current = float(json.loads(model_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    checkpoint = OUT / "generations-AMINA-evidence.jsonl"
    done = set()
    if checkpoint.exists():
        if not args.resume:
            raise SystemExit("Checkpoint exists; pass --resume to continue without duplicating requests.")
        for line in checkpoint.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                done.add((item["sample_id"], item["requirement_id"]))
    client = ChatCompletions(MODEL, max_cost_usd=current + min(MAX_INCREMENT_USD, remaining - 0.25),
                             max_completion_tokens=2048)
    prompt_hash = __import__("hashlib").sha256(_prompt_template().encode()).hexdigest()
    expected = sum(sample["requirements"] for sample in manifest["samples"].values())
    print(f"AMINA evidence arm: {len(done)}/{expected} complete; max new spend ${min(MAX_INCREMENT_USD, remaining - 0.25):.2f}; shared project cap $20.00; prompt sha256 {prompt_hash}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    stopped = False
    for sid in sorted(manifest["samples"]):
        base = CACHE / f"data/AMINA/{sid}"
        reqs = read_csv(base / "RE.csv")
        test_rows = read_csv(base / "ST.csv")
        for req in reqs:
            key = (sid, req["ID"].strip())
            if key in done:
                continue
            req_text = "\n".join(x for x in (req.get("Feature", ""), req.get("Description", "")) if x)
            tests = [{"ID": t["ID"], "Purpose": t.get("Purpose", ""), "Test steps": t.get("Test steps", "")}
                     for t in test_rows]
            prompt = _prompt_template().format(requirement=json.dumps(req, ensure_ascii=False),
                                               tests=json.dumps(tests, ensure_ascii=False))
            tests_by_id = {t["ID"]: "\n".join((t["Purpose"], t["Test steps"])) for t in tests}
            start = time.time()
            try:
                raw, meta = client.generate(prompt, temperature=0.1,
                                            system_prompt="You are a conservative software requirements traceability analyst. Return only the requested JSON. Do not provide hidden reasoning or explanations outside the JSON.",
                                            reasoning_effort="low")
                parsed = parse_evidence_links(raw)
                accepted, gate = evidence_gate(parsed, req_text, tests_by_id)
                row = {"dataset": "AMINA", "sample_id": sid, "requirement_id": req["ID"],
                       "raw_response": raw, "parsed_links": parsed,
                       "pre_gate_ids": sorted({x["test_id"].strip() for x in parsed or [] if x["test_id"].strip() in tests_by_id}),
                       "accepted_ids": sorted(accepted), "gate": gate, "valid_schema": parsed is not None,
                       "usage": meta.get("usage", {}), "cost_usd": meta.get("estimated_cost_usd"),
                       "latency_seconds": meta.get("latency_seconds"), "model": MODEL,
                       "temperature": 0.1, "reasoning_effort": "low", "prompt_sha256": prompt_hash,
                       "error": None}
            except InferenceError as exc:
                print(f"Stopped safely at {sid}/{req['ID']}: {exc}", flush=True)
                stopped = True
                break
            except Exception as exc:
                row = {"dataset": "AMINA", "sample_id": sid, "requirement_id": req["ID"],
                       "raw_response": None, "parsed_links": None, "pre_gate_ids": [],
                       "accepted_ids": [], "gate": {}, "valid_schema": False,
                       "cost_usd": None, "latency_seconds": round(time.time() - start, 3),
                       "model": MODEL, "temperature": 0.1, "reasoning_effort": "low",
                       "prompt_sha256": prompt_hash, "error": type(exc).__name__}
            with checkpoint.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            done.add(key)
            print(f"Completed {len(done)}/{expected}: {sid}/{req['ID']}", flush=True)
        if len(done) >= expected or stopped:
            break
        # A provider-cap stop leaves a valid checkpoint and is resumed explicitly.
        if client.spent_usd >= client.max_cost_usd:
            break


def _prompt_template() -> str:
    return '''For this single software requirement, identify the test cases that directly verify it. Treat test cases as candidates; do not infer a link from shared domain vocabulary alone. Return only a JSON object with this exact shape:
{{"links":[{{"test_id":"ID", "requirement_quote":"verbatim short span from Feature or Description", "test_quote":"verbatim short span from Purpose or Test steps"}}]}}
Use an empty links array when there is no supported link. Include only candidates for which both exact spans exist in the supplied source text. Do not include any prose or chain-of-thought.
Requirement: {requirement}
Candidate tests: {tests}'''


if __name__ == "__main__":
    main()
