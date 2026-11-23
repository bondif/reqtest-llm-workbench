import json

from reqtest import cli


def test_budget_status_includes_pending_and_combined_model_spend(tmp_path, monkeypatch, capsys):
    model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    model.write_text(json.dumps({
        "model": "openai/gpt-oss-20b",
        "total_cost_usd": 0.4,
        "external_groq_cost_usd": 0.1,
    }))
    project.write_text(json.dumps({
        "total_cost_usd": 0.3,
        "pending_reservations": [{"id": "r1", "model": "openai/gpt-oss-20b", "reserved_usd": 0.02}],
    }))
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "0.6")

    assert cli.main(["budget", "status"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["committed_cost_usd"] == 0.5
    assert result["pending_reservation_cost_usd"] == 0.02
    assert result["effective_cost_usd"] == 0.52
    assert result["remaining_usd"] == 0.08


def test_budget_reconcile_records_actual_and_audit_note(tmp_path, monkeypatch, capsys):
    model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    model.write_text(json.dumps({"model": "openai/gpt-oss-20b", "total_cost_usd": 0.1}))
    project.write_text(json.dumps({
        "provider": "Groq",
        "total_cost_usd": 0.12,
        "budget_limit_usd": 20,
        "pending_reservations": [{"id": "ambiguous-1", "model": "openai/gpt-oss-20b", "reserved_usd": 0.02}],
    }))
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))

    assert cli.main(["budget", "reconcile", "ambiguous-1", "--actual-cost-usd", "0.004",
                     "--note", "Verified in provider usage dashboard"]) == 0
    result = json.loads(capsys.readouterr().out)
    stored = json.loads(project.read_text())
    assert stored["total_cost_usd"] == 0.124
    assert stored["pending_reservations"] == []
    assert stored["reconciled_reservations"][0]["actual_cost_usd"] == 0.004
    assert stored["reconciled_reservations"][0]["note"] == "Verified in provider usage dashboard"
    assert result["effective_cost_usd"] == 0.124
    assert result["budget_limit_usd"] == 20


def test_budget_cli_never_displays_limit_above_project_ceiling(tmp_path, monkeypatch, capsys):
    project = tmp_path / "project.json"
    project.write_text(json.dumps({"total_cost_usd": 1.0}))
    monkeypatch.delenv("REQTEST_BUDGET_LEDGER", raising=False)
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "200")

    assert cli.main(["budget", "status", "--ledger", str(project)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["budget_limit_usd"] == 20.0
    assert result["remaining_usd"] == 19.0
