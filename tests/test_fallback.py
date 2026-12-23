import json
from pathlib import Path

import pytest

from reqtest.fallback import FallbackSelectionError, SelectedSuiteTool, select_fallback, select_portfolio


def _make_arm(root: Path, service: str, rows: list[tuple[int, bool, str]]) -> Path:
    run = root / service
    service_dir = run / service
    service_dir.mkdir(parents=True)
    tests = []
    executions = []
    for req_id, passed, body in rows:
        rel = f"generated_tests/req_{req_id}/test_api.py"
        source = service_dir / rel
        source.parent.mkdir(parents=True)
        source.write_text(body, encoding="utf-8")
        tests.append({"requirement_id": req_id, "service_name": service, "mode": "valid",
                      "mutant_index": None, "test_file": rel})
        executions.append({"requirement_id": req_id, "execution_context": "valid",
                           "passed": passed, "return_code": 0 if passed else 1})
    (service_dir / "config.json").write_text(json.dumps({
        "service": service, "requirements": [row[0] for row in rows],
        "phases": ["generate", "execute", "evaluate"], "use_precise": True,
    }), encoding="utf-8")
    (service_dir / "generation_manifest.json").write_text(json.dumps({"tests": tests}), encoding="utf-8")
    # Mutant rows are intentionally irrelevant to the selector.
    executions.append({"requirement_id": rows[0][0], "execution_context": "mutated_0",
                       "passed": True, "return_code": 0})
    (service_dir / "execution_results.json").write_text(json.dumps({"results": executions}), encoding="utf-8")
    return run


def test_select_fallback_prefers_traceable_and_uses_valid_runs_only(tmp_path):
    trace = _make_arm(tmp_path / "trace", "fastapi", [(1, True, "TRACE")])
    contract = _make_arm(tmp_path / "contract", "fastapi", [(1, True, "CONTRACT")])
    out = tmp_path / "selected"

    result = select_fallback(trace, contract, "fastapi", out)

    assert result["selection_counts"] == {"traceable": 1, "contract_fallback": 0, "neither_valid": 0}
    row = result["tests"][0]
    assert row["selection"] == "traceable"
    assert (out / row["test_file"]).read_text(encoding="utf-8") == "TRACE"
    assert result["selection_uses_mutant_results"] is False


def test_select_fallback_uses_contract_only_when_traceable_fails(tmp_path):
    trace = _make_arm(tmp_path / "trace", "fastapi", [(1, False, "TRACE")])
    contract = _make_arm(tmp_path / "contract", "fastapi", [(1, True, "CONTRACT")])

    result = select_fallback(trace, contract, "fastapi", tmp_path / "selected")

    assert result["selection_counts"]["contract_fallback"] == 1
    assert (tmp_path / "selected/generated_tests/req_1/test_api.py").read_text(encoding="utf-8") == "CONTRACT"


def test_select_fallback_marks_both_invalid_without_using_mutant_results(tmp_path):
    trace = _make_arm(tmp_path / "trace", "fastapi", [(1, False, "TRACE")])
    contract = _make_arm(tmp_path / "contract", "fastapi", [(1, False, "CONTRACT")])

    result = select_fallback(trace, contract, "fastapi", tmp_path / "selected")

    assert result["selection_counts"]["neither_valid"] == 1
    assert result["tests"][0]["selected_valid_pass"] is False
    assert "Neither candidate passed" in (tmp_path / "selected/generated_tests/req_1/test_api.py").read_text(encoding="utf-8")


def test_select_fallback_rejects_mismatched_requirement_sets(tmp_path):
    trace = _make_arm(tmp_path / "trace", "fastapi", [(1, True, "TRACE")])
    contract = _make_arm(tmp_path / "contract", "fastapi", [(2, True, "CONTRACT")])

    with pytest.raises(FallbackSelectionError, match="identical frozen requirement IDs"):
        select_fallback(trace, contract, "fastapi", tmp_path / "selected")


def test_select_portfolio_uses_priority_order_and_only_reference_passes(tmp_path):
    first = _make_arm(tmp_path / "first", "fastapi", [(1, True, "FIRST"), (2, False, "FIRST-2")])
    second = _make_arm(tmp_path / "second", "fastapi", [(1, True, "SECOND"), (2, False, "SECOND-2")])
    third = _make_arm(tmp_path / "third", "fastapi", [(1, True, "THIRD"), (2, True, "THIRD-2")])
    out = tmp_path / "selected"

    result = select_portfolio([first, second, third], "fastapi", out)

    assert result["selection_counts"] == {"candidate_1": 1, "candidate_2": 0, "candidate_3": 1, "neither_valid": 0}
    assert result["selection_uses_mutant_results"] is False
    assert (out / "generated_tests/req_1/test_api.py").read_text(encoding="utf-8") == "FIRST"
    assert (out / "generated_tests/req_2/test_api.py").read_text(encoding="utf-8") == "THIRD-2"


def test_select_portfolio_rejects_mismatched_candidates_and_duplicate_runs(tmp_path):
    first = _make_arm(tmp_path / "first", "fastapi", [(1, True, "FIRST")])
    mismatch = _make_arm(tmp_path / "mismatch", "fastapi", [(2, True, "MISMATCH")])
    with pytest.raises(FallbackSelectionError, match="frozen requirement IDs"):
        select_portfolio([first, mismatch], "fastapi", tmp_path / "mismatched-output")
    with pytest.raises(FallbackSelectionError, match="unique"):
        select_portfolio([first, first], "fastapi", tmp_path / "duplicate-output")


def test_selected_suite_tool_replays_copy_from_selection(tmp_path, monkeypatch):
    selected = tmp_path / "selected"
    test_file = selected / "generated_tests/req_7/test_api.py"
    test_file.parent.mkdir(parents=True)
    test_file.write_text("assert True\n", encoding="utf-8")
    selection = selected / "selection.json"
    selection.write_text(json.dumps({"tests": [{"requirement_id": 7, "test_file": "generated_tests/req_7/test_api.py",
                                                "selected_valid_pass": True}]}), encoding="utf-8")
    monkeypatch.setenv("REQTEST_FALLBACK_SELECTION", str(selection))
    tool = SelectedSuiteTool()
    target = tmp_path / "benchmark/generated_tests/req_7/test_api.py"

    cost = tool.generate_test("requirement", str(target), str(target.parent), "spec", "reset")

    assert cost == 0.0
    assert target.read_text(encoding="utf-8") == "assert True\n"


def test_strict_fallback_rejects_skipped_only_reference(tmp_path):
    code = "def test_x():\n    assert True\n"
    trace = _make_arm(tmp_path / "trace", "fastapi", [(1, True, "import pytest\ndef test_x():\n    pytest.skip()\n")])
    contract = _make_arm(tmp_path / "contract", "fastapi", [(1, True, code)])
    for run, summary in ((trace, "1 skipped in 0.1s"), (contract, "1 passed in 0.1s")):
        path = run / "fastapi" / "execution_results.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["results"][0]["output"] = summary
        path.write_text(json.dumps(data), encoding="utf-8")
    result = select_fallback(trace, contract, "fastapi", tmp_path / "selected", strict=True)
    assert result["reference_gate"] == "strict_pytest"
    assert result["tests"][0]["selection"] == "contract_fallback"
