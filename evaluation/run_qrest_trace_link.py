"""Run the capped, resumable ReqTest arm of the Q-REST-at trace-link study."""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import ChatCompletions, InferenceError  # noqa: E402

CACHE = ROOT / "data/cache/qrest-trace-link"
OUT = ROOT / "results/qrest-trace-link"
MODEL = "openai/gpt-oss-20b"
INCREMENTAL_CAP = 0.25
MAX_COMPLETION = 512


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ids_from_response(raw: str):
    # The upstream prompt asks for a bare list and explicitly permits curly quotes.
    candidate = raw.strip().replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    match = re.search(r"\[[\s\S]*?\]", candidate)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, list) and all(isinstance(x, str) for x in value) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="resume from completed JSONL rows")
    ap.add_argument("--run-id", choices=("run1", "run2", "default"), default="run1",
                    help="run1/run2 are PT6 repetitions; default is the Q-REST-at default prompt arm")
    ap.add_argument("--dataset", choices=("Mozilla", "BTHS", "HealthWatcher", "AMINA"), default="Mozilla",
                    help="pinned Q-REST-at dataset subset")
    args = ap.parse_args()
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is missing; no inference was attempted.")
    manifest_name = {"Mozilla": "manifest.json", "BTHS": "bths-manifest.json",
                     "HealthWatcher": "healthwatcher-manifest.json",
                     "AMINA": "amina-manifest.json"}[args.dataset]
    manifest_path = CACHE / manifest_name
    if not manifest_path.exists():
        raise SystemExit("Pinned benchmark cache is missing; run prepare_qrest_trace_link.py first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    arm_suffix = "" if args.run_id == "run1" else f"-{args.run_id}"
    dataset_suffix = "" if args.dataset == "Mozilla" else f"-{args.dataset}"
    checkpoint_name = "generations" + dataset_suffix + arm_suffix + ".jsonl"
    checkpoint = OUT / checkpoint_name
    done = set()
    if checkpoint.exists():
        if not args.resume:
            raise SystemExit("Checkpoint exists; pass --resume to continue without repeating completed calls.")
        for line in checkpoint.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                done.add((row["sample_id"], row["requirement_id"]))
    prompt_name = "default" if args.run_id == "default" else "PT6"
    system = (CACHE / f"prompts/system/list/{prompt_name}.txt").read_text(encoding="utf-8")
    user_template = (CACHE / f"prompts/user/list/{prompt_name}.txt").read_text(encoding="utf-8")
    model_ledger = ROOT / "results/groq-budget-ledger-20b.json"
    current_spend = float(json.loads(model_ledger.read_text(encoding="utf-8"))["total_cost_usd"])
    client = ChatCompletions(MODEL, max_cost_usd=current_spend + INCREMENTAL_CAP,
                             max_completion_tokens=MAX_COMPLETION)
    total = sum(info["requirements"] for info in manifest["samples"].values())
    print(f"{args.dataset} run {args.run_id} ({prompt_name} prompt): resuming {len(done)}/{total} cases; incremental model cap ${INCREMENTAL_CAP:.2f}; project cap remains $20.", flush=True)
    stopped = False
    for sample in sorted(manifest["samples"]):
        reqs = read_csv(CACHE / f"data/{args.dataset}/{sample}/RE.csv")
        tests = read_csv(CACHE / f"data/{args.dataset}/{sample}/ST.csv")
        reqs = [{k: row[k] for k in ("ID", "Feature", "Description")} for row in reqs]
        tests = [{k: row[k] for k in ("ID", "Purpose", "Test steps")} for row in tests]
        for req in reqs:
            key = (sample, req["ID"])
            if key in done:
                continue
            prompt = user_template.replace("{req}", json.dumps(req, ensure_ascii=False)).replace(
                "{tests}", json.dumps(tests, ensure_ascii=False, indent=2))
            started = time.time()
            try:
                raw, meta = client.generate(prompt, temperature=0.1, system_prompt=system,
                                            reasoning_effort="low")
                usage = meta.get("usage", {})
                row = {"dataset": args.dataset, "sample_id": sample, "requirement_id": req["ID"], "raw_response": raw,
                       "parsed_ids": ids_from_response(raw), "valid_list": ids_from_response(raw) is not None,
                       "usage": usage, "cost_usd": meta.get("estimated_cost_usd"),
                       "latency_seconds": meta.get("latency_seconds"), "finish_reason": meta.get("finish_reason"),
                       "model": MODEL, "prompt_set": prompt_name, "temperature": 0.1,
                       "reasoning_effort": "low", "error": None}
            except InferenceError as exc:
                print(f"Stopped at {sample}/{req['ID']}: {exc}", flush=True)
                stopped = True
                break
            except Exception as exc:
                row = {"dataset": args.dataset, "sample_id": sample, "requirement_id": req["ID"], "raw_response": None,
                       "parsed_ids": None, "valid_list": False, "usage": None, "cost_usd": None,
                       "latency_seconds": round(time.time() - started, 3), "model": MODEL,
                       "prompt_set": prompt_name,
                       "temperature": 0.1, "reasoning_effort": "low", "error": type(exc).__name__}
            with checkpoint.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            done.add(key)
            print(f"Completed {len(done)}/{total}: {sample}/{req['ID']}", flush=True)
        if len(done) == total:
            break
        if stopped:
            break
    print(f"{args.dataset} run {args.run_id} finished/resumable rows: {len(done)}/{total}; checkpoint: {checkpoint}")


if __name__ == "__main__":
    main()
