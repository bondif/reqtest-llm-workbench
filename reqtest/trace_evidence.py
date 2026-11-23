"""Deterministic evidence validation for requirement-to-test trace links."""
from __future__ import annotations

import json
import re
from typing import Any


def normalize_evidence(value: str) -> str:
    """Normalize only case and whitespace; do not forgive lexical substitutions."""
    return re.sub(r"\s+", " ", value).strip().casefold()


def parse_evidence_links(raw: str) -> list[dict[str, Any]] | None:
    """Parse the strict JSON evidence response, accepting a JSON array or links object."""
    candidate = raw.strip()
    try:
        value = json.loads(candidate)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}|\[[\s\S]*\]", candidate)
        if not match:
            return None
        try:
            value = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
    if isinstance(value, dict):
        value = value.get("links")
    if not isinstance(value, list):
        return None
    if any(not isinstance(row, dict) or not isinstance(row.get("test_id"), str)
           or not isinstance(row.get("requirement_quote"), str)
           or not isinstance(row.get("test_quote"), str) for row in value):
        return None
    return value


def evidence_gate(links: list[dict[str, Any]] | None, requirement_text: str,
                  tests_by_id: dict[str, str]) -> tuple[set[str], dict[str, Any]]:
    """Return only links with exact normalized evidence in both source artifacts."""
    accepted: set[str] = set()
    reasons = {"input_links": len(links or []), "accepted": 0, "unknown_test": 0,
               "empty_quote": 0, "requirement_quote_mismatch": 0, "test_quote_mismatch": 0,
               "duplicate_test": 0}
    seen: set[str] = set()
    req_norm = normalize_evidence(requirement_text)
    for row in links or []:
        test_id = row["test_id"].strip()
        if test_id in seen:
            reasons["duplicate_test"] += 1
            continue
        seen.add(test_id)
        if test_id not in tests_by_id:
            reasons["unknown_test"] += 1
            continue
        req_quote = normalize_evidence(row["requirement_quote"])
        test_quote = normalize_evidence(row["test_quote"])
        if not req_quote or not test_quote:
            reasons["empty_quote"] += 1
            continue
        if req_quote not in req_norm:
            reasons["requirement_quote_mismatch"] += 1
            continue
        if test_quote not in normalize_evidence(tests_by_id[test_id]):
            reasons["test_quote_mismatch"] += 1
            continue
        accepted.add(test_id)
    reasons["accepted"] = len(accepted)
    return accepted, reasons
