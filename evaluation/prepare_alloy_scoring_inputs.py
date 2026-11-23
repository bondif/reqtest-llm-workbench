"""Merge ReqTest Alloy JSONL generations into the artifact analyzer's input format."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from reqtest.alloy import normalize_alloy_command


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path)
    parser.add_argument("generations", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    records = {}
    for line_number, line in enumerate(args.generations.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        key = (row.get("model_id"), row.get("requirement_id", "").split("/", 1)[-1])
        if key in records:
            raise ValueError(f"duplicate generation for {key} on line {line_number}")
        records[key] = row
    merged = []
    seen = set()
    for example in dataset:
        item = {"example": example["example"], "model": example["model"], "requirements": []}
        for req in example["requirements"]:
            key = (example["id"], req["pred"])
            source = records.get(key, {})
            merged_req = dict(req)
            merged_req["instances"] = normalize_alloy_command(source.get("generated_test_code", ""))
            usage = source.get("usage") or {}
            merged_req["input tokens"] = int(usage.get("prompt_tokens", 0))
            merged_req["output tokens"] = int(usage.get("completion_tokens", 0))
            merged_req["generation_status"] = source.get("status", "missing")
            item["requirements"].append(merged_req)
            if key in records:
                seen.add(key)
        merged.append(item)
    unexpected = set(records) - seen
    if unexpected:
        raise ValueError(f"generation file contains unknown dataset requirements: {sorted(unexpected)[:5]}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(merged, indent=2, ensure_ascii=False), encoding="utf-8")
    total_requirements = sum(len(x["requirements"]) for x in merged)
    print(json.dumps({"models": len(merged), "requirements": total_requirements,
                      "generations": len(records), "missing": total_requirements - len(records),
                      "out": str(args.out)}, indent=2))


if __name__ == "__main__":
    main()
