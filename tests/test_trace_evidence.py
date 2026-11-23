from reqtest.trace_evidence import evidence_gate, normalize_evidence, parse_evidence_links


def test_parse_json_evidence_links():
    assert parse_evidence_links('{"links":[{"test_id":"T1","requirement_quote":"must","test_quote":"must"}]}')[0]["test_id"] == "T1"


def test_evidence_gate_accepts_only_exact_normalized_spans():
    rows = [
        {"test_id": "T1", "requirement_quote": "USER must log in", "test_quote": "login succeeds"},
        {"test_id": "T2", "requirement_quote": "user must log in", "test_quote": "other behavior"},
        {"test_id": "T3", "requirement_quote": "user must authenticate", "test_quote": "login succeeds"},
        {"test_id": "missing", "requirement_quote": "user must log in", "test_quote": "login succeeds"},
    ]
    accepted, summary = evidence_gate(rows, "The user must log in.", {
        "T1": "Given login succeeds", "T2": "unrelated", "T3": "login succeeds"})
    assert accepted == {"T1"}
    assert summary["accepted"] == 1
    assert summary["test_quote_mismatch"] == 1
    assert summary["requirement_quote_mismatch"] == 1
    assert summary["unknown_test"] == 1


def test_normalizer_does_not_equate_paraphrases():
    assert normalize_evidence(" A\tB ") == "a b"
    assert normalize_evidence("authenticate") not in normalize_evidence("log in")
