from __future__ import annotations

import json
import hashlib
from .data import reference_test
from .prompts import build_prompt, build_technique_prompt, OUTPUT_SCHEMA
from .retrieval import Retriever
from .llm import InferenceError


def run_generation(records, client, language="java", strategy="traceable", rag_corpus=None, temperature=0.0,
                   on_output=None):
    retriever = Retriever(rag_corpus or []) if strategy == "rag" else None
    outputs = []
    for row in records:
        examples = retriever.search(row["requirement"], 3) if retriever else None
        if examples:
            examples = [example | {"reference_test": reference_test(example, language)} for example in examples]
        gold = reference_test(row, language)
        planning_raw = None
        planning_meta = None
        planning_prompt = None
        if strategy == "ghl":
            planning_prompt = build_technique_prompt(row["requirement"], row["id"])
            planning_raw, planning_meta = client.generate(planning_prompt, temperature=temperature)
        prompt = build_prompt(row["requirement"], row["id"], language, strategy, examples,
                              techniques=planning_raw)
        try:
            raw, meta = client.generate(prompt, temperature=temperature, json_schema=OUTPUT_SCHEMA, json_mode=True)
        except InferenceError as exc:
            # Groq has intermittently returned json_validate_failed despite
            # strict-mode documentation. Retry once using JSON mode; local
            # evaluation still independently validates the returned schema.
            if "json_validate_failed" not in str(exc):
                raise
            try:
                raw, meta = client.generate(prompt, temperature=temperature, json_mode=True)
                retry_mode = "json_object"
            except InferenceError as fallback_exc:
                if "json_validate_failed" not in str(fallback_exc):
                    raise
                # Some Groq responses reject even JSON-object mode. Retry once
                # without response_format; output evaluation still enforces JSON
                # syntax and the expected schema before counting the item.
                raw, meta = client.generate(prompt, temperature=temperature)
                retry_mode = "unconstrained_json_prompt"
            meta["strict_schema_fallback"] = True
            meta["schema_retry_mode"] = retry_mode
        if planning_meta:
            usage = dict(meta.get("usage", {}))
            plan_usage = planning_meta.get("usage", {})
            for key in set(usage) | set(plan_usage):
                if isinstance(usage.get(key, 0), (int, float)) and isinstance(plan_usage.get(key, 0), (int, float)):
                    usage[key] = usage.get(key, 0) + plan_usage.get(key, 0)
            meta = meta | {"usage": usage,
                           "latency_seconds": float(meta.get("latency_seconds", 0)) + float(planning_meta.get("latency_seconds", 0)),
                           "ghl_planning_stage": {"raw_output": planning_raw, "meta": planning_meta,
                                                  "prompt_sha256": hashlib.sha256(planning_prompt.encode("utf-8")).hexdigest()}}
            if "estimated_cost_usd" in meta and "estimated_cost_usd" in planning_meta:
                meta["estimated_cost_usd"] += planning_meta["estimated_cost_usd"]
        output = {"id": row["id"], "requirement": row["requirement"], "language": language,
                  "strategy": strategy, "raw_output": raw, "reference_test": gold, "meta": meta,
                  "retrieved_ids": [r["id"] for r in examples] if examples else [],
                  "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest()}
        outputs.append(output)
        if on_output is not None:
            on_output(output)
    return outputs


def save_outputs(rows, path):
    from pathlib import Path
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
