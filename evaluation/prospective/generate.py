"""Frozen, balanced prospective prompt comparison using only Groq inference."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from reqtest.llm import ChatCompletions, InferenceError

MODELS = ("openai/gpt-oss-20b", "openai/gpt-oss-120b")
ARMS = ("published_prompt", "basic", "traceable", "contract")
WORDINGS = ("precise", "vague")
REPEATS = 3
SEED = 34672


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def prompt(case, wording, arm, schema, base):
    spec = json.dumps(schema, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if arm == "published_prompt":
        return (HERE / "baseline_prompt.txt").read_text(encoding="utf-8").format(
            scenario_description=case[wording], spec_content=spec, service_base_url=base)
    text = (
        "Write an executable self-contained Python pytest suite using requests for HTTP calls. "
        "Return Python code only. Use base URL " + base + ". "
        "Do not skip tests or use external configuration.\n"
        "Requirement: " + case[wording] + "\nOpenAPI or Swagger specification:\n" + spec
    )
    if arm in ("traceable", "contract"):
        text += ("\nInclude the exact source comment '# requirement_id: " + case["id"] + "'. "
                 "Check the requirement with explicit assertions and verify material effects where possible.")
    if arm == "contract":
        text += ("\nDerive HTTP methods, paths, parameter encoding and response expectations from the supplied contract. "
                 "Use only documented endpoints, and distinguish schema checks from behavioral assertions. "
                 "For state changes, verify persistence through subsequent documented reads. "
                 "For omitted or ambiguous values, avoid inventing a requirement.")
    return text


def extract(raw):
    blocks = re.findall(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", raw, flags=re.S | re.I)
    return ("\n\n".join(blocks) if blocks else raw).strip() + "\n" if raw.strip() else ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    data = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    calibration = json.loads((out / "calibration.json").read_text(encoding="utf-8"))
    cases = {case["id"]: case for case in data["cases"]}
    schedule = []
    for case_id, wording, arm, model, repeat in itertools.product(cases, WORDINGS, ARMS, MODELS, range(1, REPEATS + 1)):
        case = cases[case_id]
        text = prompt(case, wording, arm, calibration["schemas"][case["service"]], data["base_url"])
        record = {"id": f"{case_id}-{wording}-{arm}-{model.split('-')[-1]}-{repeat}",
                  "case_id": case_id, "wording": wording, "strategy": arm, "model": model, "repeat": repeat,
                  "prompt_sha256": digest(text.encode()), "prompt": text}
        schedule.append(record)
    random.Random(SEED).shuffle(schedule)
    files = ("cases.json", "baseline_prompt.txt", "upstream-manifest.json", "runner.py", "capture_plugin.py",
             "requirements.txt", "Dockerfile", "generate.py", "protocol.md")
    frozen = {"seed": SEED, "temperature": 0, "reasoning_effort": "low", "max_completion_tokens": 3072,
              "files": {name: digest((HERE / name).read_bytes()) for name in files},
              "calibration_sha256": digest((out / "calibration.json").read_bytes()),
              "schedule": schedule}
    manifest = out / "frozen-plan.json"
    if args.freeze:
        if manifest.exists():
            raise SystemExit("Frozen schedule already exists")
        save(manifest, frozen)
        print(f"Frozen {len(schedule)} planned calls", flush=True)
        return
    if json.loads(manifest.read_text(encoding="utf-8")) != frozen:
        raise SystemExit("Frozen plan no longer matches input files")
    os.environ["REQTEST_TOTAL_BUDGET_LEDGER"] = str(out / "budget" / "project.json")
    os.environ["REQTEST_PROJECT_COST_LIMIT_USD"] = "20"
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise SystemExit("GROQ_API_KEY is unavailable")
    errors = 0
    for i, record in enumerate(schedule, 1):
        target = out / "generations" / (record["id"] + ".json")
        if target.exists():
            existing = json.loads(target.read_text(encoding="utf-8"))
            if any(existing[k] != v for k, v in record.items()):
                raise SystemExit("Existing generation disagrees with frozen plan")
            continue
        model = record["model"]
        os.environ["REQTEST_BUDGET_LEDGER"] = str(out / "budget" / (model.split("-")[-1] + ".json"))
        client = ChatCompletions(model, base_url="https://api.groq.com/openai/v1", api_key=key,
                                 max_cost_usd=20, max_completion_tokens=3072)
        timestamp = datetime.now(timezone.utc).isoformat()
        try:
            raw, meta = client.generate(record["prompt"], temperature=0, reasoning_effort="low")
            raw = raw or ""
            source = extract(raw)
            result = {"generation_status": "returned", "raw": raw, "source": source, "metadata": meta}
            errors = 0
        except InferenceError as exc:
            message = str(exc).replace(key, "[redacted]")
            if "HTTP 401" in message or "HTTP 403" in message or "budget would be exceeded" in message or "Cost cap" in message:
                print("Generation stopped: " + message, flush=True)
                raise SystemExit(2) from None
            errors += 1
            result = {"generation_status": "provider_error", "raw": "", "source": "",
                      "error_type": type(exc).__name__, "error": message}
        save(target, {**record, **result, "timestamp_utc": timestamp})
        print(f"{i}/{len(schedule)} {record['id']} {result['generation_status']}", flush=True)
        if errors >= 4:
            raise SystemExit("Four consecutive provider failures; stop and inspect")
        if errors:
            time.sleep(10)


if __name__ == "__main__":
    main()
