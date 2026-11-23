"""Generate matched TestCase-Eval samples through ReqTest's guarded Groq client."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import ChatCompletions  # noqa: E402

OUT = ROOT / "results" / "testcase-eval"
MODEL = "openai/gpt-oss-20b"
REASONING_EFFORT = "low"
FROZEN_PROJECT_SPEND = 10.348558125
STUDY_INCREMENTAL_CAP = 2.00
SAMPLES = 20


def clean_input(text: str) -> str:
    text = text.strip()
    match = re.fullmatch(r"```(?:plaintext|text|input)?\s*\n?(.*?)\n?```", text, re.I | re.S)
    return match.group(1).strip() if match else text


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--condition", choices=("direct", "traceable"), required=True)
    parser.add_argument("--samples", type=int, default=SAMPLES)
    args = parser.parse_args()
    if args.samples < 1 or args.samples > SAMPLES:
        parser.error(f"samples must be between 1 and {SAMPLES}")
    if not os.getenv("GROQ_API_KEY"):
        parser.error("GROQ_API_KEY is required; this study is Groq-only")
    # Set a study-specific cumulative project guard below the user's $20 ceiling.
    hard_cap = min(20.0, FROZEN_PROJECT_SPEND + STUDY_INCREMENTAL_CAP)
    os.environ["REQTEST_PROJECT_COST_LIMIT_USD"] = str(hard_cap)
    client = ChatCompletions(MODEL, max_cost_usd=hard_cap, max_completion_tokens=2048)
    data = json.loads((OUT / "local-inputs.json").read_text(encoding="utf-8"))
    path = OUT / f"{args.condition}-generations.jsonl"
    done = set()
    if path.exists():
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    if record.get("status") == "complete":
                        done.add((record["problem_id"], int(record["sample_index"])))
    with path.open("a", encoding="utf-8", buffering=1) as handle:
        for task in data["tasks"]:
            for sample_index in range(1, args.samples + 1):
                key = (task["problem_id"], sample_index)
                if key in done:
                    continue
                prompt = task["official_task1_prompt"]
                if args.condition == "traceable":
                    prompt = (
                        "Before choosing the input, privately map the stated input constraints to boundary values and "
                        "structural edge cases likely to expose incorrect solutions. Do not reveal analysis. Then follow "
                        "the original task exactly and output only one complete valid test input.\n\n" + prompt
                    )
                try:
                    result, meta = client.generate(prompt, temperature=1.0, reasoning_effort=REASONING_EFFORT)
                    raw = result
                    record = {
                        "status": "complete", "problem_id": task["problem_id"], "condition": args.condition,
                        "sample_index": sample_index, "model": MODEL, "provider": "Groq",
                        "temperature": 1.0, "reasoning_effort": REASONING_EFFORT,
                        "max_completion_tokens": 2048,
                        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                        "raw_output": raw, "candidate_input": clean_input(raw), "meta": meta,
                    }
                    handle.write(json.dumps(record, ensure_ascii=False) + "\n")
                    done.add(key)
                    print(f"{args.condition} {task['problem_id']} {sample_index}/{args.samples}: ${meta['estimated_cost_usd']:.6f}", flush=True)
                except Exception as exc:
                    failure = {"status": "error", "problem_id": task["problem_id"], "condition": args.condition,
                               "sample_index": sample_index, "error": f"{type(exc).__name__}: {exc}", "time": time.time()}
                    handle.write(json.dumps(failure, ensure_ascii=False) + "\n")
                    print(failure["error"], file=sys.stderr, flush=True)
                    return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
