import json
from pathlib import Path

import pytest

import reqtest.cli as cli
from reqtest.cli import _save_partial_benchmark


def _row(record_id="R1"):
    payload = {
        "requirement_id": record_id,
        "generated_test_code": "assert response.status_code == 200",
        "test_cases": [{
            "requirement_id": record_id, "id": "TC-1", "name": "success",
            "scenario": "create an item", "preconditions": [], "steps": ["create item"],
            "expected_result": "response is successful", "assertion": "status is 200",
            "evidence": "create item",
        }],
        "assumptions": [],
    }
    return {"id": record_id, "requirement": "Create an item.", "reference_test": "assert status == 200",
            "language": "java", "strategy": "rag", "raw_output": json.dumps(payload), "meta": {}}


def test_partial_benchmark_is_scored_and_explicitly_marked_incomplete(tmp_path):
    raw = tmp_path / "rag.jsonl"
    raw.write_text(json.dumps(_row()) + "\n", encoding="utf-8")
    error = RuntimeError("HTTP 400: invalid key test-provider-key")
    manifest = _save_partial_benchmark(
        raw, tmp_path, "rag", {"model": "test-model", "temperature": 0}, 4, error,
        secrets=("test-provider-key",),
    )
    assert manifest["run_status"] == "incomplete"
    assert manifest["expected_items"] == 4
    assert manifest["completed_items"] == 1
    assert "test-provider-key" not in manifest["failure_message"]
    report = json.loads(Path(manifest["partial_evaluation"]).read_text(encoding="utf-8"))
    assert report["metadata"]["run_status"] == "incomplete"
    assert report["metadata"]["completed_items"] == 1
    assert report["summary"]["n"] == 1
    assert len(report["items"]) == 1


def test_implementation_fingerprint_changes_when_package_source_changes(tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "prompts.py").write_text("PROMPT = 'first'\n", encoding="utf-8")
    first = cli._implementation_sha256(package)
    assert first == cli._implementation_sha256(package)

    (package / "prompts.py").write_text("PROMPT = 'updated'\n", encoding="utf-8")
    second = cli._implementation_sha256(package)
    assert second != first
    expected = {key: "same" for key in cli._RESUME_FIELDS}
    saved = expected | {"implementation_sha256": first}
    expected["implementation_sha256"] = second
    with pytest.raises(ValueError, match="implementation_sha256"):
        cli._validate_resume_metadata(saved, expected)


def test_partial_benchmark_rejects_invalid_or_duplicate_checkpoint_rows(tmp_path):
    raw = tmp_path / "rag.jsonl"
    raw.write_text("{bad json}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid checkpoint JSON"):
        _save_partial_benchmark(raw, tmp_path, "rag", {}, 2, RuntimeError("failed"))
    raw.write_text(json.dumps(_row()) + "\n" + json.dumps(_row()) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate IDs"):
        _save_partial_benchmark(raw, tmp_path, "rag", {}, 2, RuntimeError("failed"))


def test_benchmark_cli_writes_partial_evaluation_when_generation_fails(tmp_path, monkeypatch, capsys):
    import reqtest.cli as cli
    from reqtest.llm import InferenceError

    dataset = tmp_path / "dataset.jsonl"
    dataset.write_text("{}\n", encoding="utf-8")
    row = _row("R1")
    class Client:
        spent_usd = 0.012
        project_spent_usd = 8.6
        def __init__(self, *args, **kwargs):
            pass

    def fail_after_checkpoint(records, client, language, strategy, rag_corpus, temperature, on_output):
        on_output(row)
        raise InferenceError("HTTP 400 spend_limit_reached")

    monkeypatch.setattr(cli, "ChatCompletions", Client)
    monkeypatch.setattr(cli, "partition_for_benchmark", lambda *args, **kwargs: ([{"id": "R1", "requirement": "Create an item.", "reference_test": "assert status == 200"}], [], {"partition": "frozen-test"}))
    monkeypatch.setattr(cli, "run_generation", fail_after_checkpoint)
    out = tmp_path / "benchmark"
    code = cli.main(["benchmark", str(dataset), "--language", "java", "--strategies", "traceable",
                     "--model", "openai/gpt-oss-120b", "--max-cost-usd", "10", "--out", str(out)])
    assert code == 2
    manifest = json.loads((out / "traceable.incomplete.json").read_text(encoding="utf-8"))
    report = json.loads((out / "traceable.partial.evaluation.json").read_text(encoding="utf-8"))
    assert manifest["completed_items"] == report["metadata"]["completed_items"] == 1
    assert report["metadata"]["run_status"] == "incomplete"
    assert report["metadata"]["project_spend_usd_so_far"] == 8.6
    assert "spend_limit_reached" in capsys.readouterr().err


def test_benchmark_resume_generates_only_missing_cases_and_marks_recovered(tmp_path, monkeypatch):
    import reqtest.cli as cli

    dataset = tmp_path / "dataset.jsonl"
    dataset.write_text("dataset\n", encoding="utf-8")
    holdout = [{"id": f"R{i}", "requirement": f"Create item {i}.", "reference_test": "assert status == 200"}
               for i in range(3)]
    monkeypatch.setattr(cli, "partition_for_benchmark", lambda *args, **kwargs: (holdout, [], {"partition": "frozen-test"}))
    monkeypatch.setattr(cli, "reference_test", lambda source, language: source["reference_test"])
    class Client:
        spent_usd = 0
        project_spent_usd = 0
        def __init__(self, *args, **kwargs): pass
    monkeypatch.setattr(cli, "ChatCompletions", Client)

    out = tmp_path / "benchmark"
    out.mkdir()
    raw = out / "rag.jsonl"
    first = _row("R0")
    first["requirement"] = holdout[0]["requirement"]
    raw.write_text(json.dumps(first) + "\n", encoding="utf-8")
    import hashlib
    digest = hashlib.sha256(dataset.read_bytes()).hexdigest()
    metadata = {"model": "openai/gpt-oss-120b", "language": "java", "strategy": "rag", "seed": 29,
                "dataset_sha256": digest, "temperature": 0.0, "max_completion_tokens": 8192,
                "retrieval_corpus_size": 0, "holdout_records_sampled": 3, "endpoint_host": "api.groq.com",
                "implementation_sha256": cli._implementation_sha256(),
                "reqtest_version": cli.__version__}
    (out / "rag.incomplete.json").write_text(json.dumps({"run_status": "incomplete", "completed_items": 1,
        "metadata": metadata}), encoding="utf-8")
    called = []
    def generate(records, client, language, strategy, rag_corpus, temperature, on_output):
        called.extend(row["id"] for row in records)
        result = []
        for source in records:
            row = _row(source["id"])
            row["requirement"] = source["requirement"]
            on_output(row)
            result.append(row)
        return result
    monkeypatch.setattr(cli, "run_generation", generate)

    code = cli.main(["benchmark", str(dataset), "--language", "java", "--strategies", "rag", "--seed", "29",
                     "--model", "openai/gpt-oss-120b", "--retrieval-corpus-size", "0", "--out", str(out), "--resume"])
    assert code == 0
    assert called == ["R1", "R2"]
    report = json.loads((out / "rag.evaluation.json").read_text(encoding="utf-8"))
    assert report["metadata"]["run_status"] == "complete"
    assert report["metadata"]["resumed_items"] == 1
    assert [item["id"] for item in report["items"]] == ["R0", "R1", "R2"]
    manifest = json.loads((out / "rag.incomplete.json").read_text(encoding="utf-8"))
    assert manifest["run_status"] == "recovered_completed"


def test_resume_rejects_incompatible_checkpoint_before_generation(tmp_path, monkeypatch):
    import reqtest.cli as cli
    dataset = tmp_path / "dataset.jsonl"
    dataset.write_text("dataset\n", encoding="utf-8")
    holdout = [{"id": "R1", "requirement": "Create item.", "reference_test": "assert status == 200"}]
    monkeypatch.setattr(cli, "partition_for_benchmark", lambda *args, **kwargs: (holdout, [], {"partition": "frozen-test"}))
    monkeypatch.setattr(cli, "ChatCompletions", lambda *args, **kwargs: object())
    out = tmp_path / "benchmark"
    out.mkdir()
    (out / "traceable.incomplete.json").write_text(json.dumps({"run_status": "incomplete", "metadata": {}}), encoding="utf-8")
    def should_not_generate(*args, **kwargs): raise AssertionError("generation should not start")
    monkeypatch.setattr(cli, "run_generation", should_not_generate)
    code = cli.main(["benchmark", str(dataset), "--strategies", "traceable", "--model", "test-model",
                     "--out", str(out), "--resume"])
    assert code == 2
