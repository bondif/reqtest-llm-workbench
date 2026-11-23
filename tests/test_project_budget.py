import json
from concurrent.futures import ThreadPoolExecutor
import io
import multiprocessing
import os
import time
import urllib.error

import pytest

from reqtest.llm import ChatCompletions, InferenceError, ProviderHTTPError


def _budget_process_worker(model_path, project_path, barrier, queue):
    import reqtest.llm as llm

    os.environ["REQTEST_BASE_URL"] = "https://api.groq.com/openai/v1"
    os.environ["GROQ_API_KEY"] = "test-key"
    os.environ["REQTEST_BUDGET_LEDGER"] = str(model_path)
    os.environ["REQTEST_TOTAL_BUDGET_LEDGER"] = str(project_path)
    os.environ["REQTEST_PROJECT_COST_LIMIT_USD"] = "0.0004"
    llm.shutil.which = lambda _: None

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 1000},
            }).encode()

    def fake_urlopen(request, timeout):
        time.sleep(0.2)
        return Response()

    llm.urllib.request.urlopen = fake_urlopen
    client = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=10, max_completion_tokens=1000)
    barrier.wait(timeout=10)
    try:
        client.generate("x" * 100)
        queue.put("ok")
    except InferenceError as error:
        queue.put(str(error))


def test_project_budget_blocks_combined_spend_before_network(tmp_path, monkeypatch):
    per_model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    per_model.write_text(json.dumps({"model": "openai/gpt-oss-20b", "total_cost_usd": 0.0}))
    project.write_text(json.dumps({"total_cost_usd": 19.999}))
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(per_model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "200")
    client = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=20, max_completion_tokens=8192)
    assert client.project_budget_limit_usd == 20
    with pytest.raises(InferenceError, match="Project-wide Groq budget"):
        client.generate("small prompt")


def test_project_budget_uses_model_and_external_spend_when_project_total_is_stale(tmp_path, monkeypatch):
    ledgers = {
        "openai/gpt-oss-120b": tmp_path / "120b.json",
        "openai/gpt-oss-20b": tmp_path / "20b.json",
        "qwen/qwen3.8-27b": tmp_path / "qwen.json",
    }
    ledgers["openai/gpt-oss-120b"].write_text(json.dumps({
        "model": "openai/gpt-oss-120b", "total_cost_usd": 0.00005,
        "external_groq_cost_usd": 0.0001,
    }))
    ledgers["openai/gpt-oss-20b"].write_text(json.dumps({
        "model": "openai/gpt-oss-20b", "total_cost_usd": 0.0001,
    }))
    ledgers["qwen/qwen3.8-27b"].write_text(json.dumps({
        "model": "qwen/qwen3.8-27b", "total_cost_usd": 0.00005,
    }))
    project = tmp_path / "project.json"
    project.write_text(json.dumps({"total_cost_usd": 0.0}))
    monkeypatch.setattr("reqtest.llm.GROQ_MODEL_LEDGER", {k: str(v) for k, v in ledgers.items()})
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(ledgers["openai/gpt-oss-20b"]))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "0.00035")
    monkeypatch.setattr("reqtest.llm.shutil.which", lambda _: None)
    monkeypatch.setattr(
        "reqtest.llm.urllib.request.urlopen",
        lambda *args, **kwargs: pytest.fail("request must be blocked before network access"),
    )

    client = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=10, max_completion_tokens=500)
    with pytest.raises(InferenceError, match="Project-wide Groq budget"):
        client.generate("x" * 100)
    assert client.project_spent_usd == pytest.approx(0.0003)


def test_project_budget_deduplicates_relative_and_absolute_ledger_paths(tmp_path, monkeypatch):
    ledger_dir = tmp_path / "results"
    ledger_dir.mkdir()
    ledger_values = {
        "120b.json": {"model": "openai/gpt-oss-120b", "total_cost_usd": 0.1,
                      "external_groq_cost_usd": 0.01},
        "20b.json": {"model": "openai/gpt-oss-20b", "total_cost_usd": 0.2},
        "qwen.json": {"model": "qwen/qwen3.8-27b", "total_cost_usd": 0.1},
    }
    for filename, contents in ledger_values.items():
        (ledger_dir / filename).write_text(json.dumps(contents))
    project = ledger_dir / "project.json"
    project.write_text(json.dumps({"total_cost_usd": 0.0}))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("reqtest.llm.GROQ_MODEL_LEDGER", {
        "openai/gpt-oss-120b": "results/120b.json",
        "openai/gpt-oss-20b": "results/20b.json",
        "qwen/qwen3.8-27b": "results/qwen.json",
    })
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    # The active ledger is absolute while the model map above uses relative paths.
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str((ledger_dir / "120b.json").resolve()))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project.resolve()))

    client = ChatCompletions("openai/gpt-oss-120b", max_cost_usd=1, max_completion_tokens=500)
    assert client.project_spent_usd == pytest.approx(0.41)


def test_unknown_usage_keeps_durable_reservation_and_blocks_reuse(tmp_path, monkeypatch):
    model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    model.write_text(json.dumps({"model": "openai/gpt-oss-20b", "total_cost_usd": 0.0}))
    project.write_text(json.dumps({"total_cost_usd": 0.0, "budget_limit_usd": 0.0000105}))
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "0.0000105")
    monkeypatch.setattr("reqtest.llm.shutil.which", lambda _: "curl.exe")
    monkeypatch.setattr("reqtest.llm.sys.platform", "win32")

    requests = []
    client = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=1, max_completion_tokens=10)
    client._generate_with_curl = lambda _body: (
        requests.append(_body)
        or {"choices": [{"message": {"content": "response"}}]}
    )

    with pytest.raises(InferenceError, match="no token usage") as error:
        client.generate("x" * 100)
    assert "$0.0000105000" in str(error.value)

    record = json.loads(project.read_text())
    assert len(record["pending_reservations"]) == 1
    assert record["pending_reservations"][0]["reserved_usd"] == pytest.approx(0.0000105)
    assert client.project_spent_usd == pytest.approx(0.0000105)

    # A second process/client cannot treat the unpriced call as free headroom.
    second = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=1, max_completion_tokens=10)
    with pytest.raises(InferenceError, match="Project-wide Groq budget"):
        second.generate("x" * 100)
    assert len(requests) == 1


@pytest.mark.parametrize("transport", ["urllib", "curl"])
def test_groq_authorization_denial_releases_reservation(tmp_path, monkeypatch, transport):
    model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    project.write_text(json.dumps({"total_cost_usd": 0.0}))
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    if transport == "urllib":
        monkeypatch.setattr("reqtest.llm.sys.platform", "linux")

        def deny(*_args, **_kwargs):
            raise urllib.error.HTTPError(
                "https://api.groq.com/openai/v1/chat/completions", 403, "Forbidden", {},
                io.BytesIO(b"error code: 1010"),
            )

        monkeypatch.setattr("reqtest.llm.urllib.request.urlopen", deny)
    else:
        monkeypatch.setattr("reqtest.llm.sys.platform", "win32")
        monkeypatch.setattr("reqtest.llm.shutil.which", lambda _: "curl.exe")

    client = ChatCompletions("openai/gpt-oss-20b", max_cost_usd=1, max_completion_tokens=10)
    if transport == "curl":
        client._generate_with_curl = lambda _body: (_ for _ in ()).throw(ProviderHTTPError(403, "code=1010"))

    with pytest.raises(InferenceError, match="denied.*reservation was released"):
        client.generate("small test prompt")

    record = json.loads(project.read_text())
    assert record["total_cost_usd"] == 0.0
    assert record["pending_reservations"] == []
    assert client.project_spent_usd == 0.0
    assert client.pending_project_reservations_usd == 0.0


def test_concurrent_clients_share_serialized_project_budget(tmp_path, monkeypatch):
    per_model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    per_model.write_text(json.dumps({"model": "openai/gpt-oss-20b", "total_cost_usd": 0.0}))
    project.write_text(json.dumps({"total_cost_usd": 0.0, "budget_limit_usd": 0.0004}))
    monkeypatch.setenv("REQTEST_BASE_URL", "https://api.groq.com/openai/v1")
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.setenv("REQTEST_BUDGET_LEDGER", str(per_model))
    monkeypatch.setenv("REQTEST_TOTAL_BUDGET_LEDGER", str(project))
    monkeypatch.setenv("REQTEST_PROJECT_COST_LIMIT_USD", "0.0004")
    monkeypatch.setattr("reqtest.llm.shutil.which", lambda _: None)

    response_payload = json.dumps({
        "choices": [{"message": {"content": "ok"}}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 1000},
    }).encode()
    calls = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return response_payload

    def fake_urlopen(request, timeout):
        calls.append(request)
        return Response()

    monkeypatch.setattr("reqtest.llm.urllib.request.urlopen", fake_urlopen)
    clients = [ChatCompletions("openai/gpt-oss-20b", max_cost_usd=10, max_completion_tokens=1000)
               for _ in range(2)]

    def call(client):
        try:
            client.generate("x" * 100)
            return "ok"
        except InferenceError as error:
            return str(error)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(call, clients))

    assert results.count("ok") == 1
    assert sum("Project-wide Groq budget" in result for result in results) == 1
    assert len(calls) == 1
    assert json.loads(project.read_text())["total_cost_usd"] == pytest.approx(0.0003075)


def test_separate_processes_cannot_overrun_project_budget(tmp_path):
    model = tmp_path / "model.json"
    project = tmp_path / "project.json"
    model.write_text(json.dumps({"model": "openai/gpt-oss-20b", "total_cost_usd": 0.0}))
    project.write_text(json.dumps({"total_cost_usd": 0.0, "budget_limit_usd": 0.0004}))
    context = multiprocessing.get_context("spawn")
    barrier = context.Barrier(2)
    queue = context.Queue()
    processes = [context.Process(target=_budget_process_worker,
                                 args=(str(model), str(project), barrier, queue)) for _ in range(2)]
    for process in processes:
        process.start()
    for process in processes:
        process.join(15)
    try:
        assert all(not process.is_alive() for process in processes)
        assert [process.exitcode for process in processes] == [0, 0]
        results = [queue.get(timeout=2) for _ in processes]
        assert results.count("ok") == 1
        assert sum("Project-wide Groq budget" in result for result in results) == 1
        assert json.loads(project.read_text())["total_cost_usd"] == pytest.approx(0.0003075)
    finally:
        for process in processes:
            if process.is_alive():
                process.terminate()
                process.join(3)
