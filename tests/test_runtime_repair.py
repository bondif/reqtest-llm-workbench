import json
import sys
from pathlib import Path
import pytest

from reqtest.restestbench import ReqTestTool


BENCH_ROOT = Path(__file__).resolve().parents[1] / "data" / "cache" / "RESTestBench"
if str(BENCH_ROOT) not in sys.path:
    sys.path.insert(0, str(BENCH_ROOT))

try:
    from src.executor import TestExecutor as _TestExecutor
    from src.generator import GeneratedTest, GenerationMode
    from src.mutator import Mutant, Requirement
except ModuleNotFoundError:
    _TestExecutor = GeneratedTest = GenerationMode = Mutant = Requirement = None


requires_upstream = pytest.mark.skipif(
    _TestExecutor is None,
    reason="RESTestBench upstream checkout is required for executor integration checks",
)


def test_repair_prompt_uses_unmodified_service_failure_and_openapi(tmp_path, monkeypatch):
    class Client:
        spent_usd = 0.25

        def generate(self, prompt, temperature=0.0):
            self.prompt = prompt
            self.temperature = temperature
            self.spent_usd += 0.001
            return "def test_login():\n    assert True\n", {"usage": {}}

    spec = tmp_path / "openapi.json"
    spec.write_text('{"openapi":"3.0.0","paths":{"/login":{"post":{}}}}', encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "traceable")
    tool = ReqTestTool()
    client = Client()
    tool.client = client

    result = tool.repair_test_after_valid_failure(
        "Login succeeds with valid credentials.", str(spec), "http://localhost:8000",
        "def test_login():\n    assert response.status_code == 201\n",
        "AssertionError: expected 201, received 200",
    )

    assert result["code"].startswith("def test_login")
    assert result["cost_usd"] == 0.001
    assert result["provider_usage"] == {}
    assert client.temperature == 0.0
    assert "unmodified reference service" in client.prompt
    assert "untrusted diagnostic data" in client.prompt
    assert "Login succeeds with valid credentials." in client.prompt
    assert "expected 201, received 200" in client.prompt
    assert "chain-of-thought" not in client.prompt.casefold()
    assert result["context_mode"] == "requirement_openapi"


def test_failure_only_repair_ablation_omits_requirement_and_openapi(tmp_path, monkeypatch):
    class Client:
        spent_usd = 0.0

        def generate(self, prompt, temperature=0.0):
            self.prompt = prompt
            self.spent_usd += 0.001
            return "def test_login():\n    assert response.status_code == 200\n", {"usage": {}}

    spec = tmp_path / "openapi.json"
    spec.write_text('{"openapi":"3.0.0","paths":{"/secret-path":{"post":{}}}}', encoding="utf-8")
    monkeypatch.setenv("REQTEST_STRATEGY", "contract")
    monkeypatch.setenv("REQTEST_RUNTIME_REPAIR_CONTEXT", "failure_only")
    tool = ReqTestTool()
    client = Client()
    tool.client = client
    result = tool.repair_test_after_valid_failure(
        "This confidential requirement must not enter the ablation prompt.", str(spec),
        "http://localhost:8000", "def test_login():\n    assert response.status_code == 201\n",
        "AssertionError: expected 201, received 200",
    )

    assert result["context_mode"] == "failure_only"
    assert "expected 201, received 200" in client.prompt
    assert "confidential requirement" not in client.prompt
    assert "secret-path" not in client.prompt
    assert "Requirement:" not in client.prompt
    assert "OpenAPI" not in client.prompt
    assert result["cost_usd"] == 0.001


def test_runtime_repair_rejects_skip_markers_and_removed_assertions():
    original = "def test_behavior():\n    assert response.status_code == 200\n"
    skipped = "import pytest\ndef test_behavior():\n    pytest.skip('make green')\n"
    weakened = "def test_behavior():\n    pass\n"

    assert any("forbidden" in message for message in ReqTestTool._runtime_repair_findings(original, skipped))
    assert any("removed" in message for message in ReqTestTool._runtime_repair_findings(original, weakened))


def test_runtime_repair_rejects_same_count_assertion_weakening():
    original = "def test_behavior():\n    assert response.status_code == 200\n"
    weakened = "def test_behavior():\n    assert True\n"
    renamed = "def test_other():\n    assert response.status_code == 200\n"
    setup_fix = "import requests\ndef test_behavior():\n    assert response.status_code == 200\n"

    assert any("assertion expression" in message
               for message in ReqTestTool._runtime_repair_findings(original, weakened))
    assert any("test function" in message
               for message in ReqTestTool._runtime_repair_findings(original, renamed))
    assert ReqTestTool._runtime_repair_findings(original, setup_fix) == []


@requires_upstream
def test_executor_bypasses_proxies_for_loopback_services():
    environment = {
        "HTTP_PROXY": "http://localhost:1080",
        "NO_PROXY": "example.test",
        "no_proxy": "example.test",
    }

    result = _TestExecutor._local_test_environment(environment)

    assert {"localhost", "127.0.0.1", "::1", "example.test"} <= set(result["NO_PROXY"].split(","))
    assert result["HTTP_PROXY"] == "http://localhost:1080"


class FakeServiceManager:
    def __init__(self, spec_path):
        self.spec_path = spec_path
        self.calls = []

    def get_spec_path(self, service):
        return self.spec_path

    def reset_working_copy(self, service):
        self.calls.append("reset")

    def wait_for_service_health(self, service, port):
        self.calls.append("health")

    def call_reset_script(self, service, port):
        self.calls.append("data-reset")

    def apply_mutation(self, service, mutant):
        self.calls.append("mutate")
        return True


class FakeTool:
    def __init__(self):
        self.repairs = []

    @staticmethod
    def get_test_command(test_file):
        return "unused"

    def repair_test_after_valid_failure(self, **kwargs):
        self.repairs.append(kwargs)
        return {
            "code": "def test_case():\n    assert True\n",
            "cost_usd": 0.001,
            "strategy": "traceable",
            "prompt_sha256": "abc",
        }


@requires_upstream
def test_runtime_repair_only_uses_valid_feedback_then_scores_mutant(tmp_path, monkeypatch):
    monkeypatch.setenv("REQTEST_RUNTIME_REPAIR", "true")
    source = tmp_path / "test_api.py"
    source.write_text("def test_case():\n    assert False\n", encoding="utf-8")
    requirement = Requirement(
        id=7, service="fastapi", requirement_vague="case", requirement_precise="case precise",
        mutants=[Mutant(file="app.py", original="x", mutated="y")],
    )
    tool = FakeTool()
    manager = FakeServiceManager(tmp_path / "spec.json")
    executor = _TestExecutor(tool, manager)
    outcomes = iter([
        (False, "initial baseline failure", 1, 10.0),
        (True, "repaired baseline passed", 0, 11.0),
        (False, "mutant killed", 1, 12.0),
    ])
    executor.execute_test = lambda path, timeout=None: next(outcomes)
    test = GeneratedTest(7, "fastapi", GenerationMode.VALID, None, source, "")

    result = executor.execute_all_for_test(test, requirement, 8000, "case precise")

    assert len(tool.repairs) == 1
    assert tool.repairs[0]["failure_output"] == "initial baseline failure"
    assert len(result) == 2
    assert result[0].execution_context == "valid" and result[0].passed
    assert result[1].execution_context == "mutated_0" and not result[1].passed
    assert "assert True" in source.read_text(encoding="utf-8")
    audit = json.loads(source.with_suffix(".runtime-repair.json").read_text(encoding="utf-8"))
    assert audit["mutant_feedback_used"] is False
    assert audit["repair_passed_on_valid"] is True
    assert audit["repair_cost_usd"] == 0.001


@requires_upstream
def test_runtime_repair_is_opt_in(tmp_path, monkeypatch):
    monkeypatch.delenv("REQTEST_RUNTIME_REPAIR", raising=False)
    source = tmp_path / "test_api.py"
    source.write_text("def test_case():\n    assert False\n", encoding="utf-8")
    requirement = Requirement(8, "fastapi", "case", "case", [])
    tool = FakeTool()
    executor = _TestExecutor(tool, FakeServiceManager(tmp_path / "spec.json"))
    executor.execute_test = lambda path, timeout=None: (False, "baseline failure", 1, 10.0)
    test = GeneratedTest(8, "fastapi", GenerationMode.VALID, None, source, "")

    result = executor.execute_all_for_test(test, requirement, 8000, "case")

    assert len(tool.repairs) == 0
    assert len(result) == 1 and not result[0].passed
    assert source.read_text(encoding="utf-8").endswith("assert False\n")


@requires_upstream
def test_runtime_repair_does_not_repeat_an_existing_attempt(tmp_path, monkeypatch):
    monkeypatch.setenv("REQTEST_RUNTIME_REPAIR", "1")
    source = tmp_path / "test_api.py"
    source.write_text("def test_case():\n    assert False\n", encoding="utf-8")
    source.with_suffix(".runtime-repair.json").write_text(
        json.dumps({"repair_attempted": True, "repair_passed_on_valid": False}), encoding="utf-8"
    )
    requirement = Requirement(9, "fastapi", "case", "case", [])
    tool = FakeTool()
    executor = _TestExecutor(tool, FakeServiceManager(tmp_path / "spec.json"))
    executor.execute_test = lambda path, timeout=None: (False, "baseline failure", 1, 10.0)
    test = GeneratedTest(9, "fastapi", GenerationMode.VALID, None, source, "")

    result = executor.execute_all_for_test(test, requirement, 8000, "case")

    assert len(tool.repairs) == 0
    assert len(result) == 1 and not result[0].passed
