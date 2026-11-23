import json
from pathlib import Path
import pytest

from reqtest.generate import run_generation
from reqtest.llm import ChatCompletions, InferenceError
from reqtest.cli import _effective_cost_cap
from reqtest.prompts import OUTPUT_SCHEMA, build_prompt


def test_output_schema_has_closed_required_objects():
    assert OUTPUT_SCHEMA["additionalProperties"] is False
    assert set(OUTPUT_SCHEMA["required"]) == set(OUTPUT_SCHEMA["properties"])
    case = OUTPUT_SCHEMA["properties"]["test_cases"]["items"]
    assert case["additionalProperties"] is False
    assert set(case["required"]) == set(case["properties"])


def test_run_generation_sends_schema_and_records_output():
    class Client:
        def __init__(self):
            self.schema = None

        def generate(self, prompt, temperature=0.0, json_mode=False, json_schema=None):
            self.schema = json_schema
            payload = {
                "requirement_id": "R1", "generated_test_code": "// test",
                "test_cases": [{"requirement_id": "R1", "id": "TC-1", "name": "create",
                                "scenario": "create item", "preconditions": [], "steps": ["create"],
                                "expected_result": "created", "assertion": "status is 200",
                                "evidence": "create an item"}],
                "assumptions": [],
            }
            return json.dumps(payload), {"json_schema": True}

    client = Client()
    rows = run_generation([{"id": "R1", "requirement": "Create an item."}], client, strategy="traceable")
    assert client.schema is OUTPUT_SCHEMA
    assert len(rows) == 1
    assert rows[0]["id"] == "R1"
    assert rows[0]["meta"]["json_schema"] is True


def test_ghl_generation_runs_auditable_two_stage_pipeline_and_combines_usage():
    class Client:
        def __init__(self):
            self.calls = []

        def generate(self, prompt, temperature=0.0, json_mode=False, json_schema=None):
            self.calls.append((prompt, json_schema))
            if json_schema is None:
                return "1. Boundary-value analysis: test the stated item limit.", {
                    "usage": {"prompt_tokens": 4, "completion_tokens": 3},
                    "latency_seconds": 1.0, "estimated_cost_usd": 0.000001,
                }
            payload = {
                "requirement_id": "R1", "generated_test_code": "// test",
                "test_cases": [{"requirement_id": "R1", "id": "TC-1", "name": "limit",
                                "scenario": "add the stated maximum", "preconditions": [],
                                "steps": ["add items"], "expected_result": "accepted",
                                "assertion": "no error", "evidence": "maximum of five items"}],
                "assumptions": [],
            }
            return json.dumps(payload), {
                "usage": {"prompt_tokens": 10, "completion_tokens": 20},
                "latency_seconds": 2.0, "estimated_cost_usd": 0.000002,
            }

    client = Client()
    rows = run_generation([{"id": "R1", "requirement": "The cart allows a maximum of five items."}],
                          client, strategy="ghl")
    assert len(client.calls) == 2
    assert client.calls[0][1] is None
    assert client.calls[1][1] is OUTPUT_SCHEMA
    assert "Boundary-value analysis" in client.calls[1][0]
    assert rows[0]["meta"]["usage"]["prompt_tokens"] == 14
    assert rows[0]["meta"]["usage"]["completion_tokens"] == 23
    assert rows[0]["meta"]["latency_seconds"] == 3.0
    assert rows[0]["meta"]["estimated_cost_usd"] == pytest.approx(0.000003)
    assert rows[0]["meta"]["ghl_planning_stage"]["raw_output"] == "1. Boundary-value analysis: test the stated item limit."


def test_ghl_final_prompt_requires_intermediate_techniques():
    with pytest.raises(ValueError, match="planning stage"):
        build_prompt("A requirement", "R1", strategy="ghl")


def test_run_generation_retries_without_response_format_after_two_schema_errors():
    class Client:
        def __init__(self):
            self.calls = []

        def generate(self, prompt, temperature=0.0, json_mode=False, json_schema=None):
            self.calls.append((json_mode, json_schema))
            if len(self.calls) < 3:
                raise InferenceError("HTTP 400 json_validate_failed")
            return '{"requirement_id":"R1","generated_test_code":"pass",' \
                   '"test_cases":[],"assumptions":[]}', {"json_schema": False}

    client = Client()
    rows = run_generation([{"id": "R1", "requirement": "Create an item."}], client,
                          strategy="traceable")
    assert len(client.calls) == 3
    assert client.calls[0][1] is OUTPUT_SCHEMA
    assert client.calls[1] == (True, None)
    assert client.calls[2] == (False, None)
    assert rows[0]["meta"]["strict_schema_fallback"] is True
    assert rows[0]["meta"]["schema_retry_mode"] == "unconstrained_json_prompt"


def test_groq_budget_guard_refuses_before_network_call(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(ledger))
    client = ChatCompletions("openai/gpt-oss-120b", base_url="https://api.groq.com/openai/v1",
                             api_key="test-key", max_cost_usd=0.001)
    called = False

    def unexpected_call(_body):
        nonlocal called
        called = True
        raise AssertionError("network must not be reached when the budget reservation exceeds the cap")

    client._generate_with_curl = unexpected_call
    try:
        client.generate("test request")
    except InferenceError as exc:
        assert "Cost cap would be exceeded" in str(exc)
    else:
        raise AssertionError("expected the request to be rejected by the cost guard")
    assert not called
    assert not ledger.exists()


def test_groq_20b_pricing_is_loaded_for_hard_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(tmp_path / "20b-ledger.json"))
    client = ChatCompletions("openai/gpt-oss-20b", base_url="https://api.groq.com/openai/v1",
                             api_key="test", max_cost_usd=18)
    assert client.input_cost_per_million == 0.075
    assert client.output_cost_per_million == 0.30


def test_groq_qwen38_pricing_reasoning_control_and_budget_ledger(tmp_path, monkeypatch):
    model_ledger = tmp_path / "qwen-ledger.json"
    project_ledger = tmp_path / "project-ledger.json"
    project_ledger.write_text(json.dumps({"total_cost_usd": 0.0, "budget_limit_usd": 20.0}))
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model_ledger))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project_ledger))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "20")
    client = ChatCompletions("qwen/qwen3.8-27b", base_url="https://api.groq.com/openai/v1",
                             api_key="test", max_cost_usd=1, max_completion_tokens=64)
    assert client.input_cost_per_million == 0.80
    assert client.output_cost_per_million == 4.00
    requests = []

    def response(body):
        requests.append(json.loads(body))
        return {"choices": [{"message": {"content": '{"score": 4}'}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 8}}

    client._generate_with_curl = response
    text, metadata = client.generate("rate", reasoning_effort="none")
    assert text == '{"score": 4}'
    assert requests[0]["reasoning_effort"] == "none"
    assert metadata["reasoning_effort"] == "none"
    assert json.loads(model_ledger.read_text())["total_cost_usd"] == pytest.approx(0.000048)
    assert json.loads(project_ledger.read_text())["total_cost_usd"] == pytest.approx(0.000048)
    assert json.loads(project_ledger.read_text()).get("pending_reservations", []) == []


def test_groq_gpt_oss_reasoning_effort_is_forwarded(tmp_path, monkeypatch):
    model_ledger = tmp_path / "gpt-oss-ledger.json"
    project_ledger = tmp_path / "project-ledger.json"
    project_ledger.write_text(json.dumps({"total_cost_usd": 0.0, "budget_limit_usd": 20.0}))
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model_ledger))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project_ledger))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "20")
    client = ChatCompletions("openai/gpt-oss-20b", base_url="https://api.groq.com/openai/v1",
                             api_key="test", max_cost_usd=1, max_completion_tokens=64)
    requests = []

    def response(body):
        requests.append(json.loads(body))
        return {"choices": [{"message": {"content": "input"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 8}}

    client._generate_with_curl = response
    text, metadata = client.generate("prompt", reasoning_effort="low")
    assert text == "input"
    assert requests[0]["reasoning_effort"] == "low"
    assert metadata["reasoning_effort"] == "low"
    with pytest.raises(ValueError, match="reasoning_effort"):
        client.generate("prompt", reasoning_effort="none")


def test_groq_20b_uses_default_cap(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    assert _effective_cost_cap("openai/gpt-oss-20b", None, None) == 20.0


def test_groq_qwen38_uses_default_cap(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test")
    assert _effective_cost_cap("qwen/qwen3.8-27b", None, None) == 20.0


@pytest.mark.parametrize(("model", "ledger_name"), [
    ("openai/gpt-oss-120b", "groq-budget-ledger.json"),
    ("openai/gpt-oss-20b", "groq-budget-ledger-20b.json"),
    ("qwen/qwen3.8-27b", "groq-budget-ledger-qwen38.json"),
])
def test_groq_models_select_separate_default_ledgers(tmp_path, monkeypatch, model, ledger_name):
    monkeypatch.delenv("REQTEST_BUDGET_LEDGER", raising=False)
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(tmp_path / "project.json"))
    client = ChatCompletions(model, base_url="https://api.groq.com/openai/v1",
                             api_key="test", max_cost_usd=1)
    assert client.budget_ledger == Path("results") / ledger_name


def test_system_prompt_counts_toward_cost_reservation(tmp_path, monkeypatch):
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(tmp_path / "system-ledger.json"))
    client = ChatCompletions("openai/gpt-oss-20b", base_url="https://api.groq.com/openai/v1",
                             api_key="test", max_cost_usd=0.001, max_completion_tokens=0)
    with pytest.raises(InferenceError, match="Cost cap"):
        client.generate("x", system_prompt="s" * 20000)


def test_groq_budget_ledger_retries_transient_windows_replace_error(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    project_ledger = tmp_path / "project-ledger.json"
    project_ledger.write_text(json.dumps({"total_cost_usd": 0.0}))
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(ledger))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project_ledger))
    client = ChatCompletions("openai/gpt-oss-120b", base_url="https://api.groq.com/openai/v1",
                             api_key="test-key", max_cost_usd=0.1)
    client._generate_with_curl = lambda _body: {
        "choices": [{"message": {"content": "{}"}}],
        "usage": {"prompt_tokens": 12, "completion_tokens": 4},
    }
    original_replace = Path.replace
    failures_left = {str(ledger): 1, str(project_ledger): 1}

    def transient_replace_error(path, target):
        nonlocal failures_left
        if path.suffix == ".tmp" and str(target) in failures_left and failures_left[str(target)]:
            failures_left[str(target)] -= 1
            raise PermissionError("transient sharing violation")
        return original_replace(path, target)

    monkeypatch.setattr(Path, "replace", transient_replace_error)
    client.generate("test request")
    assert failures_left == {str(ledger): 0, str(project_ledger): 0}
    assert json.loads(ledger.read_text())['total_cost_usd'] > 0
    assert json.loads(project_ledger.read_text())['total_cost_usd'] > 0
    assert not ledger.with_suffix('.json.tmp').exists()
    assert not project_ledger.with_suffix('.json.tmp').exists()
