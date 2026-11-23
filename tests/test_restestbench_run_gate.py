import json

from integrations.restestbench.check_run import validate_run


def _write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def test_accepts_nonempty_complete_run(tmp_path):
    service = tmp_path / "fastapi"
    _write_json(service / "generation_manifest.json", {"tests": [{"id": "TC-1"}]})
    _write_json(service / "execution_results.json", {"total_executions": 2, "results": [{}, {}]})
    _write_json(service / "evaluation_results.json", {
        "summary": {"total_requirements": 1, "total_tests": 1}, "requirements": [{"id": 1}]
    })

    assert validate_run(tmp_path, ["fastapi"], ["generate", "execute", "evaluate"]) == []


def test_rejects_skipped_service_even_if_runner_exit_was_zero(tmp_path):
    service = tmp_path / "fastapi"
    _write_json(service / "config.json", {"service": "fastapi"})

    errors = validate_run(tmp_path, ["fastapi"], ["generate", "execute", "evaluate"])

    assert any("missing generation_manifest.json" in error for error in errors)
    assert any("missing execution_results.json" in error for error in errors)
    assert any("missing evaluation_results.json" in error for error in errors)


def test_rejects_empty_generation_manifest(tmp_path):
    _write_json(tmp_path / "fastapi" / "generation_manifest.json", {"tests": []})

    errors = validate_run(tmp_path, ["fastapi"], ["generate"])

    assert errors == ["fastapi: generation manifest contains no tests"]


def test_generation_only_phase_does_not_require_execution_artifacts(tmp_path):
    _write_json(tmp_path / "fastapi" / "generation_manifest.json", {"tests": [{"id": "TC-1"}]})

    assert validate_run(tmp_path, ["fastapi"], ["generate"]) == []
