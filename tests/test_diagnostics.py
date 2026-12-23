from reqtest.diagnostics import source_evidence, execution_evidence, pytest_summary
from reqtest.cli import main

def test_strict_requires_executed_tests():
    src = source_evidence("def test_example():\n    assert True\n", "A1")
    assert src["syntax_valid"] and src["assertion_sites"] == [2]
    for output, status in (("1 skipped in 0.1s", "skipped_only"), ("no tests ran", "unknown_execution")):
        result = execution_evidence(src, 0, output)
        assert not result["strict_pass"] and result["status"] == status
    result = execution_evidence(src, 0, "1 passed in 0.1s", assertion_sites_executed=[1, 2])
    assert result["strict_pass"] and result["assertion_observed"]
    assert result["assertion_sites_executed"] == [2]

def test_failure_taxonomy_and_marker():
    src = source_evidence("# requirement_id: A1\nimport pytest\n\ndef test_x():\n    pytest.skip()\n", "A1")
    assert src["trace_id_present"] and src["skip_sites"] == 1
    assert execution_evidence(src, 2, "1 error in 0.1s")["status"] == "collection_or_setup_error"
    assert execution_evidence(src, 1, "E AssertionError\n1 failed in 0.1s")["assertion_failure"]
    assert execution_evidence(src, None, timed_out=True)["status"] == "timeout"
    assert execution_evidence(source_evidence(""), None)["status"] == "empty_source"
    assert execution_evidence(source_evidence("def test_"), None)["status"] == "syntax_error"
    assert pytest_summary("1 xfailed, 1 passed in 0.02s")["xfailed"] == 1

def test_cli_diagnosis(tmp_path, capsys):
    file = tmp_path / "test_example.py"
    log = tmp_path / "result.txt"
    file.write_text("def test_x():\n    assert True\n")
    log.write_text("1 passed in 0.01s")
    assert main(["diagnose", str(file), "--pytest-output", str(log), "--returncode", "0"]) == 0
    assert '"strict_pass": true' in capsys.readouterr().out
