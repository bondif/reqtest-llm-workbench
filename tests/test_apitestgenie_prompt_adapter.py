from __future__ import annotations

import json
from pathlib import Path
from urllib.error import URLError

import pytest

from integrations.restestbench import apitestgenie_prompt_tool as adapter


requires_apitestgenie_source = pytest.mark.skipif(
    not adapter._prompt_source().is_file(),
    reason="Pinned APITestGenie source must be obtained separately for prompt adaptation checks",
)


class FakeClient:
    def __init__(self, *args, **kwargs):
        self.spent_usd = 0.0

    def generate(self, prompt, temperature, system_prompt):
        assert temperature == 0.0
        assert "FastAPI requirement" in prompt
        assert "http://127.0.0.1:8000" in prompt
        assert "Python" in system_prompt and "pytest" in system_prompt
        assert "axios" not in system_prompt.lower()
        code = "def test_requirement():\n    assert True"
        return f"REQUIREMENT:\nsummary\nENDPOINTS:\nGET /x\nTEST:\n```python\n{code}\n```", {
            "usage": {"prompt_tokens": 10, "completion_tokens": 10},
            "latency_seconds": 0.1,
        }


class HealthyResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


@requires_apitestgenie_source
def test_prompt_adapter_extracts_code_and_writes_audit(tmp_path: Path, monkeypatch):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"openapi": "3.0.0", "servers": [{"url": "http://localhost:8000"}], "paths": {}}), encoding="utf-8")
    target = tmp_path / "tests" / "test.py"
    monkeypatch.setattr(adapter, "ChatCompletions", FakeClient)
    monkeypatch.setattr(adapter.urllib.request, "urlopen", lambda *_args, **_kwargs: HealthyResponse())
    tool = adapter.APITestGeniePromptTool()

    cost = tool.generate_test(
        "FastAPI requirement", str(target), str(target.parent), str(spec), "reset.sh",
        service_base_url="http://localhost:8000",
    )

    assert cost == 0
    assert tool.get_test_command(str(target)) == f'"{adapter.sys.executable}" -m pytest "{target}" -v --tb=short'
    assert target.read_text(encoding="utf-8") == "def test_requirement():\n    assert True\n"
    audit = json.loads(target.with_suffix(".prompt-audit.json").read_text(encoding="utf-8"))
    assert audit["attempts"] == 1
    assert audit["code_extracted"] is True
    assert audit["service_base_url"] == "http://127.0.0.1:8000"


def test_unhealthy_service_fails_before_model_client_is_created(tmp_path: Path, monkeypatch):
    def no_service(*_args, **_kwargs):
        raise URLError("no local benchmark target")

    monkeypatch.setattr(adapter.urllib.request, "urlopen", no_service)

    class MustNotBeCreated:
        def __init__(self, *_args, **_kwargs):
            raise AssertionError("inference client must not be created for an unhealthy target")

    monkeypatch.setattr(adapter, "ChatCompletions", MustNotBeCreated)
    target = tmp_path / "test.py"
    tool = adapter.APITestGeniePromptTool()
    with pytest.raises(RuntimeError, match="refusing inference"):
        tool.generate_test("req", str(target), str(tmp_path), "missing.json", "reset.sh")
    assert not target.exists()


@requires_apitestgenie_source
def test_prompt_source_uses_explicit_project_root(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("REQTEST_PROJECT_ROOT", str(root))
    assert adapter._prompt_source() == root / "integrations" / "apitestgenie" / "src" / "generate.py"
    assert "default_system_prompt" in adapter._prompt_source().read_text(encoding="utf-8")
