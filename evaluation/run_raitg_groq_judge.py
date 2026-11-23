"""Run a capped, blinded Groq judge pass over the RAITG review packet.

This is an auxiliary automated assessment, not a substitute for human review.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import ChatCompletions  # noqa: E402

PACKET = ROOT / "results/raitg-four-service-120b/human-review"
OUT = PACKET / "auto-judge"
MODEL = "openai/gpt-oss-20b"
INCREMENTAL_CAP = 1.00
RUBRIC = [
    "requirement_coverage_1_5",
    "test_correctness_1_5",
    "unsupported_claims_1_5",
    "actionability_1_5",
]
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        **{name: {"type": "integer", "minimum": 1, "maximum": 5} for name in RUBRIC},
        "evidence": {"type": "string"},
    },
    "required": RUBRIC + ["evidence"],
}
SYSTEM = (
    "You are an evaluator of requirement-based software tests. Rate only the supplied artifact. "
    "Use the requirement as the specification and the test source as evidence. Do not infer who "
    "created it. Give integer scores from 1 (poor) to 5 (strong). For unsupported_claims, 1 means "
    "no material behavior is assumed beyond the requirement, and 5 means several important "
    "behaviors or expected results are unsupported; lower is better. "
    "For actionability, assess whether a developer could execute or adapt the tests. Return only "
    "the requested JSON fields. Do not provide hidden reasoning; evidence must be one concise sentence."
)


def parse_object(text: str) -> dict:
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text[match.start():])
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            continue
    raise ValueError("No JSON object found in judge response: " + text[:500])


def main() -> int:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise SystemExit("GROQ_API_KEY is not set; no inference was run.")
    os.environ.setdefault("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    os.environ.setdefault("REQTEST_BUDGET_LEDGER", str(ROOT / "results/groq-budget-ledger-20b.json"))
    os.environ.setdefault("REQTEST_TOTAL_BUDGET_LEDGER", str(ROOT / "results/groq-budget-total.json"))
    os.environ.setdefault("REQTEST_PROJECT_COST_LIMIT_USD", "20")
    OUT.mkdir(parents=True, exist_ok=True)
    raw_path = OUT / "responses.jsonl"
    ratings_path = OUT / "ratings.csv"
    source_rows = list(csv.DictReader((PACKET / "annotation.csv").open(encoding="utf-8-sig", newline="")))
    completed = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            try:
                record = json.loads(line)
                if record.get("status") == "ok":
                    completed[record["item_id"]] = record
            except (json.JSONDecodeError, KeyError):
                continue
    ledger_path = ROOT / "results/groq-budget-ledger-20b.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    current_model_spend = float(ledger["total_cost_usd"])
    client = ChatCompletions(
        MODEL, max_cost_usd=current_model_spend + INCREMENTAL_CAP,
        max_completion_tokens=16384,
    )
    with raw_path.open("a", encoding="utf-8", newline="") as raw:
        for index, row in enumerate(source_rows, 1):
            item_id = row["item_id"]
            if item_id in completed:
                continue
            prompt = (
                "Assess this anonymous test artifact. It was sampled from a study comparing "
                "approaches; its source is intentionally undisclosed.\n\n"
                f"REQUIREMENT\n{row['requirement']}\n\nTEST SOURCE\n{row['generated_output']}\n\n"
                "Return one JSON object with integer keys " + ", ".join(RUBRIC)
                + " and string key evidence. No markdown."
            )
            record = {"item_id": item_id, "model": MODEL}
            try:
                text, metadata = client.generate(prompt, temperature=0,
                                                 system_prompt=SYSTEM)
                parsed = parse_object(text)
                if any(not isinstance(parsed.get(metric), int) or not 1 <= parsed[metric] <= 5
                       for metric in RUBRIC) or not isinstance(parsed.get("evidence"), str):
                    raise ValueError("Judge response failed local schema validation")
                record.update({"status": "ok", "ratings": {m: parsed[m] for m in RUBRIC},
                               "evidence": parsed["evidence"], "usage": metadata.get("usage"),
                               "cost_usd": metadata.get("estimated_cost_usd")})
                completed[item_id] = record
            except Exception as exc:  # retain the failure for resumability/audit
                record.update({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
            raw.write(json.dumps(record, ensure_ascii=False) + "\n")
            raw.flush()
            if index % 20 == 0 or index == len(source_rows):
                print(f"Processed {index}/{len(source_rows)}; successful={len(completed)}")

    with ratings_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["item_id", *RUBRIC, "reviewer_id", "comments"])
        writer.writeheader()
        for item_id, record in sorted(completed.items()):
            writer.writerow({"item_id": item_id, **record["ratings"],
                             "reviewer_id": "groq_gpt_oss_20b", "comments": record["evidence"]})
    print(json.dumps({"source_items": len(source_rows), "rated": len(completed),
                      "failed": len(source_rows) - len(completed),
                      "incremental_cap_usd": INCREMENTAL_CAP,
                      "model_spend_usd": json.loads(ledger_path.read_text(encoding="utf-8"))["total_cost_usd"],
                      "project_spend_usd": json.loads((ROOT / "results/groq-budget-total.json").read_text(encoding="utf-8"))["total_cost_usd"],
                      "ratings": str(ratings_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
