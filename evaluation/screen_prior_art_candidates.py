#!/usr/bin/env python3
"""Create a transparent, rule-assisted title/abstract triage of saved search hits.

This is not a substitute for human screening and deliberately labels uncertainty.
It operates only on the frozen API response file and makes no network/LLM calls.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "results/literature/systematic-refresh-2026-10-12/search-manifest.json"
OUT = ROOT / "results/literature/systematic-refresh-2026-10-12/candidate-triage.csv"

DIRECT = re.compile(r"requirement|openapi|rest\s*api|acceptance test|test case generation|test generation|test-case generation|traceability", re.I)
TEST = re.compile(r"test(?:s|ing)?|mutation|oracle|fault detection", re.I)
LLM = re.compile(r"large language model|\bllm\b|generative ai|chatgpt|retrieval.?augmented", re.I)
API = re.compile(r"\bapi\b|openapi|rest\s*api|web service", re.I)


def abstract_from_openalex(value: dict | None) -> str:
    if not isinstance(value, dict):
        return ""
    positions: list[tuple[int, str]] = []
    for word, indexes in value.items():
        positions.extend((i, word) for i in indexes)
    return " ".join(word for _, word in sorted(positions))


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = []
    for item in data["candidates"]:
        records = item.get("records", [])
        abstracts = []
        for rec in records:
            abstract = rec.get("abstract") or rec.get("summary") or abstract_from_openalex(rec.get("abstract_inverted_index"))
            if abstract:
                abstracts.append(" ".join(abstract.split()))
        abstract = max(abstracts, key=len, default="")
        title = item.get("title", "")
        text = f"{title} {abstract}"
        has_direct = bool(DIRECT.search(text)) and bool(TEST.search(text))
        has_llm = bool(LLM.search(text))
        has_api = bool(API.search(text))
        if has_direct and has_llm:
            decision, reason = "priority-review", "Rule match: requirement/traceability/API-test concept plus LLM; inspect full text and artifact."
        elif has_direct and not has_llm:
            decision, reason = "adjacent-review", "Requirement/test concept matched, but LLM connection was absent from indexed title/abstract."
        elif has_llm and TEST.search(text):
            decision, reason = "adjacent-review", "LLM and testing matched, but direct requirements-to-tests/API scope was not detected."
        elif not abstract:
            decision, reason = "uncertain-metadata", "No abstract/summary in returned records; title-only rules cannot exclude."
        else:
            decision, reason = "low-priority", "No target-scope rule match in title/available abstract; not a definitive exclusion."
        rows.append({
            "doi": item.get("doi") or "", "title": title,
            "sources": ";".join(item.get("sources", [])),
            "queries": ";".join(item.get("queries", [])),
            "abstract_available": str(bool(abstract)).lower(),
            "rule_triage": decision, "triage_reason": reason,
            "full_text_verified": "no", "human_screened": "no",
            "notes": "Rule-assisted discovery triage only; do not treat as inclusion/exclusion."
        })
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    counts = {}
    for row in rows:
        counts[row["rule_triage"]] = counts.get(row["rule_triage"], 0) + 1
    print(json.dumps({"candidates": len(rows), "triage_counts": counts, "output": str(OUT)}, indent=2))


if __name__ == "__main__":
    main()
