"""Exercise one inference-identity difference using pinned ASSERT code and ReqTest."""
from __future__ import annotations

import ast
import hashlib
import inspect
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSERT_ROOT = ROOT / "data/cache/assert-audit"
ASSERT_COMMIT = "49848007ee2d4e208a5cf53a046f4ef164860720"
ASSERT_SOURCE_SHA256 = "faee1307f6d9282f24d808f1410f7e699948af65dff83626e165d29bf9a0f9a2"
ASSERT_INFERENCE = ASSERT_ROOT / "assert_ai/stages/inference.py"


def load_assert_fingerprint():
    from assert_ai.core.config_model import ModelConfig

    source_bytes = ASSERT_INFERENCE.read_bytes()
    source = source_bytes.decode("utf-8")
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    if source_hash != ASSERT_SOURCE_SHA256:
        raise RuntimeError(f"Pinned ASSERT source hash mismatch: {source_hash}")
    tree = ast.parse(source, filename=str(ASSERT_INFERENCE))
    function = next(node for node in tree.body
                    if isinstance(node, ast.FunctionDef) and node.name == "_inference_config_fingerprint")
    module = ast.Module(body=[function], type_ignores=[])
    namespace = {"hashlib": hashlib, "json_module": json, "Path": Path, "ModelConfig": ModelConfig}
    exec(compile(module, str(ASSERT_INFERENCE), "exec",
                 flags=__future__.annotations.compiler_flag), namespace)
    return namespace["_inference_config_fingerprint"], source_hash


def main() -> None:
    sys.path.insert(0, str(ASSERT_ROOT))
    from assert_ai.core.config_model import EvaluationConfig, InferenceConfig, ModelConfig, TargetConfig, TesterConfig
    from reqtest import __version__
    from reqtest.cli import _RESUME_FIELDS, _implementation_sha256, _validate_resume_metadata

    commit = subprocess.run(["git", "-C", str(ASSERT_ROOT), "rev-parse", "HEAD"],
                            check=True, capture_output=True, text=True).stdout.strip()
    if commit != ASSERT_COMMIT:
        raise RuntimeError(f"Unexpected ASSERT commit: {commit}")
    fingerprint, source_hash = load_assert_fingerprint()
    resume_source = ASSERT_INFERENCE.read_text(encoding="utf-8")
    source_resume_checks = {
        "config_mismatch_discards_artifact": "stored_hash is not None and stored_hash != config_hash" in resume_source,
        "completed_case_ids_loaded": "completed_test_case_ids.add(str(sid))" in resume_source,
        "pending_cases_skip_completed_ids": "not in completed_test_case_ids" in resume_source,
        "target_temperature_used_at_runtime": "target_temperature = target.model.temperature" in resume_source,
        "target_system_prompt_used_at_runtime": 'target_system_prompt = str(target.system_prompt or "").strip() or None' in resume_source,
    }
    assert all(source_resume_checks.values())

    with tempfile.TemporaryDirectory() as temporary:
        test_set_path = Path(temporary) / "test-set.jsonl"
        test_set_path.write_text(
            '{"test_case_id":"case-1","type":"prompt","prompt":"same prompt"}\n',
            encoding="utf-8",
        )
        evaluation = EvaluationConfig(
            tester=TesterConfig("judge-model"),
            inference=InferenceConfig(max_turns=1, concurrency=1),
        )
        original_target = TargetConfig(
            model=ModelConfig(name="target-model", temperature=0.0, max_tokens=128),
            system_prompt="original target instruction",
        )
        temperature_target = TargetConfig(
            model=ModelConfig(name="target-model", temperature=0.7, max_tokens=128),
            system_prompt="original target instruction",
        )
        prompt_target = TargetConfig(
            model=ModelConfig(name="target-model", temperature=0.0, max_tokens=128),
            system_prompt="changed target instruction",
        )
        original_hash = fingerprint(original_target, evaluation, 128, test_set_path=test_set_path)
        temperature_hash = fingerprint(temperature_target, evaluation, 128, test_set_path=test_set_path)
        prompt_hash = fingerprint(prompt_target, evaluation, 128, test_set_path=test_set_path)
        assert original_hash == temperature_hash == prompt_hash

    # ASSERT's resume implementation trusts existing rows when the stored config
    # hash matches, then skips test_case_ids already present in inference_set.jsonl.
    fingerprint_source = inspect.getsource(fingerprint)
    assert "target.model.temperature" not in fingerprint_source
    assert "target.system_prompt" not in fingerprint_source

    saved = {
        "model": "openai/gpt-oss-20b", "language": "java", "strategy": "traceable",
        "seed": 42, "dataset_sha256": "frozen-dataset-hash", "temperature": 0.0,
        "max_completion_tokens": 128, "retrieval_corpus_size": 0,
        "holdout_records_sampled": 1, "endpoint_host": "api.groq.com",
        "implementation_sha256": _implementation_sha256(),
        "reqtest_version": __version__,
    }
    current = saved | {"temperature": 0.7}
    assert set(saved) >= set(_RESUME_FIELDS)
    try:
        _validate_resume_metadata(saved, current)
    except ValueError as exc:
        reqtest_outcome = f"rejected: {exc}"
    else:
        raise AssertionError("ReqTest accepted a resume after generation temperature changed")

    result = {
        "assert_commit": commit,
        "assert_inference_source_sha256": source_hash,
        "changed_variables": ["target.model.temperature", "target.system_prompt"],
        "test_set_content_unchanged": True,
        "assert_fingerprint_changed": False,
        "assert_temperature_change_changed_fingerprint": False,
        "assert_system_prompt_change_changed_fingerprint": False,
        "assert_resume_source_checks": source_resume_checks,
        "assert_resume_outcome": "same hash; pinned resume branch loads and skips completed test_case_id",
        "reqtest_temperature_is_resume_field": True,
        "reqtest_resume_outcome": reqtest_outcome,
        "llm_inference": False,
        "scope": "one source-level identity dimension; not a full runtime or field-wide comparison",
    }
    output = ROOT / "results/assert-reqtest-resume-identity/analysis.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    import __future__
    import inspect
    main()
