"""Transparent automatic proxies for evaluating generated test specifications."""
from __future__ import annotations

import json
import re
from collections import Counter

WORD = re.compile(r"[a-zA-Z_][a-zA-Z_0-9]*|\d+(?:\.\d+)?")
ASSERTION = re.compile(r"\b(assert|expect|should|verify|assertEquals|assertTrue|assertFalse|assertThat|toBe|toEqual|toContain|toThrow)\b", re.I)
TEST_NAME = re.compile(r"\b(test\w*|it|describe|@Test|\[Test\]|public void test\w*)\b", re.I)


def parse_json(output: str):
    try:
        return json.loads(output), None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", output, re.S)
        if match:
            try:
                return json.loads(match.group()), "model wrapped JSON in extra text"
            except json.JSONDecodeError:
                pass
        return None, "invalid_json"


def token_f1(prediction: str, reference: str) -> float:
    p, r = Counter(x.casefold() for x in WORD.findall(prediction)), Counter(x.casefold() for x in WORD.findall(reference))
    if not p or not r:
        return 0.0
    overlap = sum((p & r).values())
    precision, recall = overlap / sum(p.values()), overlap / sum(r.values())
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def evaluate_one(raw_output: str, requirement_id: str, reference_test: str = "", requirement: str = ""):
    parsed, warning = parse_json(raw_output)
    if not isinstance(parsed, dict):
        return {"valid_json": 0, "valid_output_schema": 0, "schema_valid_rate": 0, "traceability": 0, "evidence_support": 0,
                "nonempty": int(bool(raw_output.strip())), "test_case_count": 0, "assertion_rate": 0,
                "reference_token_f1": 0.0, "warnings": [warning]}
    cases = parsed.get("test_cases", [])
    if not isinstance(cases, list):
        cases = []
        warning = "test_cases is not an array"
    valid_output_schema = int(isinstance(parsed.get("requirement_id"), str)
                              and isinstance(parsed.get("generated_test_code"), str)
                              and bool(parsed.get("generated_test_code", "").strip())
                              and isinstance(parsed.get("test_cases"), list))
    case_ids = [str(case.get("requirement_id", "")) for case in cases if isinstance(case, dict)]
    traced = parsed.get("requirement_id") == requirement_id and bool(case_ids) and all(identifier == requirement_id for identifier in case_ids)
    schema_fields = {"requirement_id", "id", "name", "scenario", "preconditions", "steps", "expected_result", "assertion", "evidence"}
    valid_cases = [c for c in cases if isinstance(c, dict)]
    schema_rate = sum(schema_fields <= c.keys() for c in valid_cases) / max(1, len(cases))
    source = str(parsed.get("generated_test_code", ""))
    assertion_rate = sum(bool(str(c.get("assertion", "")).strip()) for c in cases if isinstance(c, dict)) / max(1, len(cases))
    evidence_scores = [token_f1(str(c.get("evidence", "")), requirement) for c in valid_cases]
    return {
        "valid_json": 1, "valid_output_schema": valid_output_schema, "schema_valid_rate": schema_rate, "traceability": int(traced),
        "evidence_support": sum(evidence_scores) / max(1, len(evidence_scores)),
        "nonempty": int(bool(cases)), "test_case_count": len(cases),
        "assertion_rate": assertion_rate, "reference_token_f1": token_f1(source, reference_test),
        "warnings": [warning] if warning else [], "assumptions_count": len(parsed.get("assumptions", [])) if isinstance(parsed.get("assumptions", []), list) else 0,
    }


def aggregate(rows):
    n = max(1, len(rows))
    keys = ("valid_json", "valid_output_schema", "schema_valid_rate", "traceability", "evidence_support", "nonempty", "test_case_count", "assertion_rate", "reference_token_f1", "assumptions_count", "latency_seconds", "prompt_tokens", "completion_tokens")
    return {key: sum(float(row.get(key, 0)) for row in rows) / n for key in keys} | {"n": len(rows)}
