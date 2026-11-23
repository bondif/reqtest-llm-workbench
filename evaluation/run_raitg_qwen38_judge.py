"""Run a second, cross-family blinded judge pass under a hard Groq spend cap."""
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
OUT = PACKET / "auto-judge-qwen38"
MODEL = "qwen/qwen3.8-27b"
INCREMENTAL_CAP = 1.00
RUBRIC = ["requirement_coverage_1_5", "test_correctness_1_5",
          "unsupported_claims_1_5", "actionability_1_5"]
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        **{name: {"type": "integer", "minimum": 1, "maximum": 5} for name in RUBRIC},
        "evidence": {"type": "string"},
    },
    "required": RUBRIC + ["evidence"],
}
SYSTEM = (
    "You are evaluating requirement-based software tests. Rate only the supplied anonymous "
    "artifact using the supplied requirement as the specification. Do not infer its source. "
    "Use integer scores 1 (poor) to 5 (strong). For unsupported_claims, 1 means no material "
    "behavior beyond the requirement is assumed; 5 means several important behaviors or expected "
    "results are unsupported (lower is better). For actionability, assess whether a developer can "
    "execute or adapt the test. Return exactly the requested JSON object. No hidden reasoning or "
    "reasoning trace; evidence is one concise sentence."
)


def parse_object(text: str) -> dict:
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            obj, _ = decoder.raw_decode(text[match.start():])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    raise ValueError("No JSON object found in judge response: " + text[:300])


def main() -> int:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY is not set; no inference was run.")
    os.environ.setdefault("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    os.environ.setdefault("REQTEST_BUDGET_LEDGER", str(ROOT / "results/groq-budget-ledger-qwen38.json"))
    os.environ.setdefault("REQTEST_TOTAL_BUDGET_LEDGER", str(ROOT / "results/groq-budget-total.json"))
    os.environ.setdefault("REQTEST_PROJECT_COST_LIMIT_USD", "20")
    OUT.mkdir(parents=True, exist_ok=True)
    raw_path, ratings_path = OUT / "responses.jsonl", OUT / "ratings.csv"
    rows = list(csv.DictReader((PACKET / "annotation.csv").open(encoding="utf-8-sig", newline="")))
    succeeded = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
                if item.get("status") == "ok":
                    succeeded[item["item_id"]] = item
            except (json.JSONDecodeError, KeyError):
                continue

    ledger_path = ROOT / "results/groq-budget-ledger-qwen38.json"
    current_spend = json.loads(ledger_path.read_text(encoding="utf-8"))["total_cost_usd"] if ledger_path.exists() else 0.0
    client = ChatCompletions(MODEL, max_cost_usd=current_spend + INCREMENTAL_CAP,
                             max_completion_tokens=512)
    with raw_path.open("a", encoding="utf-8", newline="") as raw:
        for i, row in enumerate(rows, start=1):
            item_id = row["item_id"]
            if item_id in succeeded:
                continue
            prompt = (
                "Assess this one anonymous test artifact. Its author/method is undisclosed.\n\n"
                f"REQUIREMENT\n{row['requirement']}\n\nTEST SOURCE\n{row['generated_output']}\n\n"
                "Return one JSON object with integer fields " + ", ".join(RUBRIC)
                + " and a concise string field evidence."
            )
            record = {"item_id": item_id, "model": MODEL}
            try:
                text, meta = client.generate(prompt, temperature=0, json_schema=SCHEMA,
                                             system_prompt=SYSTEM, reasoning_effort="none")
                obj = parse_object(text)
                if any(type(obj.get(k)) is not int or not 1 <= obj[k] <= 5 for k in RUBRIC):
                    raise ValueError("Judge scores failed local 1–5 validation")
                if not isinstance(obj.get("evidence"), str):
                    raise ValueError("Judge evidence must be a string")
                record.update({"status": "ok", "ratings": {k: obj[k] for k in RUBRIC},
                               "evidence": obj["evidence"], "usage": meta.get("usage"),
                               "cost_usd": meta.get("estimated_cost_usd")})
                succeeded[item_id] = record
            except Exception as exc:
                record.update({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
            raw.write(json.dumps(record, ensure_ascii=False) + "\n")
            raw.flush()
            if i % 20 == 0 or i == len(rows):
                print(f"Processed {i}/{len(rows)}; successful={len(succeeded)}")

    with ratings_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["item_id", *RUBRIC, "reviewer_id", "comments"])
        writer.writeheader()
        for item_id, record in sorted(succeeded.items()):
            writer.writerow({"item_id": item_id, **record["ratings"],
                             "reviewer_id": "groq_qwen38_27b", "comments": record["evidence"]})
    shared = json.loads((ROOT / "results/groq-budget-total.json").read_text(encoding="utf-8"))
    model_spend = json.loads(ledger_path.read_text(encoding="utf-8"))["total_cost_usd"]
    print(json.dumps({"rated": len(succeeded), "items": len(rows), "failed": len(rows) - len(succeeded),
                      "model_spend_usd": model_spend, "project_spend_usd": shared["total_cost_usd"],
                      "project_cap_usd": shared["budget_limit_usd"], "ratings": str(ratings_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
