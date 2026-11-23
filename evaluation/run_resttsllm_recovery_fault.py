#!/usr/bin/env python3
"""Offline fault-injection probe of the pinned RestTSLLM batch runner.

This dynamically loads the third-party LLMProcessor but replaces provider
transport with a deterministic in-memory stub. Tiny adapters for tqdm,
python-dotenv, and the three JSONPath expressions keep the probe offline and
avoid installing the comparator's dependency set. No source in the comparator
checkout is modified.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import sys
import types

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_COMPARATOR = ROOT / "data/cache/resttsllm/llm-processor"


def install_dependency_adapters() -> None:
    class Progress:
        def __init__(self, total: int):
            self.total = total

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def update(self, _amount: int = 1):
            pass

    tqdm_module = types.ModuleType("tqdm")
    tqdm_module.tqdm = Progress
    sys.modules["tqdm"] = tqdm_module

    dotenv_module = types.ModuleType("dotenv")
    dotenv_module.load_dotenv = lambda *_args, **_kwargs: False
    sys.modules["dotenv"] = dotenv_module

    class Match:
        def __init__(self, value):
            self.value = value

    class Expression:
        def __init__(self, expression: str):
            self.expression = expression

        def find(self, data):
            paths = {
                "choices[0].message.content": lambda d: d["choices"][0]["message"]["content"],
                "usage.prompt_tokens": lambda d: d["usage"]["prompt_tokens"],
                "usage.completion_tokens": lambda d: d["usage"]["completion_tokens"],
            }
            if self.expression not in paths:
                raise ValueError(f"unsupported JSONPath in offline adapter: {self.expression}")
            return [Match(paths[self.expression](data))]

    jsonpath_module = types.ModuleType("jsonpath_ng")
    jsonpath_module.parse = Expression
    sys.modules["jsonpath_ng"] = jsonpath_module


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--comparator", type=Path, default=DEFAULT_COMPARATOR)
    parser.add_argument("--out", type=Path, required=True,
                        help="new output directory; existing paths are rejected")
    args = parser.parse_args()
    comparator = args.comparator.resolve()
    out = args.out.resolve()
    if not (comparator / "modules/llm_processor.py").is_file():
        raise SystemExit(f"RestTSLLM source not found: {comparator}")
    if out.exists():
        raise SystemExit(f"refusing to reuse existing output directory: {out}")

    import requests

    install_dependency_adapters()
    sys.path.insert(0, str(comparator))
    processor_module = importlib.import_module("modules.llm_processor")
    LLMProcessor = processor_module.LLMProcessor

    out.mkdir(parents=True)
    prompts = out / "prompts"
    prompts.mkdir()
    (prompts / "0_system_command.txt").write_text("Fixture system prompt", encoding="utf-8")
    requirements = [
        "Requirement one: accept a valid request.",
        "Requirement two: reject an invalid request.",
        "Requirement three: preserve existing data.",
    ]
    for i, requirement in enumerate(requirements, start=1):
        (prompts / f"{i:02d}_requirement.txt").write_text(requirement, encoding="utf-8")

    config = out / "config.json"
    config.write_text(json.dumps({"fixture": {
        "model": "offline-fixture", "url": "http://127.0.0.1/not-called",
        "headers": {},
        "cost_by_million": {"input": 0.1, "output": 0.2},
    }}), encoding="utf-8")
    output = out / "batch-output"
    transport: list[dict] = []
    successful_responses: list[str] = []
    fail_once = {"enabled": True}

    class Response:
        status_code = 200

        def __init__(self, index: int):
            self.index = index

        def json(self):
            return {"choices": [{"message": {"content": f"fixture-result-{self.index}"}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5}}

    def fake_post(url, headers=None, data=None, **_kwargs):
        payload = json.loads(data)
        last_user = next(message["content"] for message in reversed(payload["messages"])
                         if message["role"] == "user")
        transport.append({"url": url, "prompt": last_user})
        if fail_once["enabled"] and len(transport) == 2:
            fail_once["enabled"] = False
            raise requests.ConnectionError("injected interruption after first completed prompt")
        successful_responses.append(last_user)
        return Response(len(transport))

    requests.post = fake_post
    processor = LLMProcessor(str(config), temperature=0.0)
    processor_module.time.sleep = lambda _seconds: None
    try:
        processor.process_many(["fixture"], str(prompts), "0_system_command.txt", str(output), sleep=0)
    except requests.ConnectionError:
        first_run_files = sorted(path.name for path in output.glob("*_result.txt"))
        first_run_contents = {path.name: path.read_text(encoding="utf-8")
                              for path in output.glob("*_result.txt")}
    else:
        raise AssertionError("the deterministic interruption was not observed")

    calls_before_rerun = len(transport)
    processor.process_many(["fixture"], str(prompts), "0_system_command.txt", str(output), sleep=0)
    final_files = sorted(path.name for path in output.glob("*_result.txt"))
    final_contents = {path.name: path.read_text(encoding="utf-8") for path in output.glob("*_result.txt")}
    prompt_counts = {req: sum(row["prompt"] == req for row in transport) for req in requirements}

    # Use ReqTest's actual CLI and run_generation/checkpoint path with a stub
    # inference client. Keep the three user requirements byte-for-byte equal.
    import reqtest.cli as reqtest_cli
    from reqtest.llm import InferenceError
    reqtest_out = out / "reqtest-benchmark"
    reqtest_out.mkdir()
    dataset = out / "same-requirements.jsonl"
    rows = [{"id": f"R{i}", "requirement": requirement,
             "reference_test": "assert response.status_code == 200", "language": "java"}
            for i, requirement in enumerate(requirements, start=1)]
    dataset.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    original_partition = reqtest_cli.partition_for_benchmark
    original_client = reqtest_cli.ChatCompletions
    reqtest_requests: list[str] = []
    reqtest_successes: list[str] = []
    reqtest_fail_once = {"enabled": True}

    class ReqTestFixtureClient:
        spent_usd = 0.0
        project_spent_usd = 0.0

        def __init__(self, *_args, **_kwargs):
            pass

        def generate(self, prompt, **_kwargs):
            match = re.search(r"Requirement ID: ([^\n]+)", prompt)
            requirement_id = match.group(1) if match else "unknown"
            reqtest_requests.append(requirement_id)
            if reqtest_fail_once["enabled"] and len(reqtest_requests) == 2:
                reqtest_fail_once["enabled"] = False
                raise InferenceError("injected interruption on request 2")
            reqtest_successes.append(requirement_id)
            payload = {
                "requirement_id": requirement_id,
                "generated_test_code": "assert response.status_code == 200",
                "test_cases": [{
                    "requirement_id": requirement_id, "id": "TC-1", "name": "status",
                    "scenario": "verify response status", "preconditions": [],
                    "steps": ["send request"], "expected_result": "status is 200",
                    "assertion": "response.status_code == 200", "evidence": "response",
                }],
                "assumptions": [],
            }
            return json.dumps(payload), {"usage": {"prompt_tokens": 10, "completion_tokens": 20}}

    reqtest_cli.partition_for_benchmark = lambda *_args, **_kwargs: (rows, [], {"partition": "fault-fixture"})
    reqtest_cli.ChatCompletions = ReqTestFixtureClient
    previous_base_url = os.environ.get("REQTEST_BASE_URL")
    os.environ["REQTEST_BASE_URL"] = "http://127.0.0.1/offline-fixture"
    base_args = ["benchmark", str(dataset), "--language", "java", "--strategies", "basic",
                 "--model", "offline-fixture", "--limit", "3", "--retrieval-corpus-size", "0",
                 "--out", str(reqtest_out)]
    try:
        reqtest_first_exit = reqtest_cli.main(base_args)
        reqtest_first_checkpoint = json.loads((reqtest_out / "basic.incomplete.json").read_text(encoding="utf-8"))
        reqtest_calls_before_resume = len(reqtest_requests)
        reqtest_resume_exit = reqtest_cli.main(base_args + ["--resume"])
    finally:
        reqtest_cli.partition_for_benchmark = original_partition
        reqtest_cli.ChatCompletions = original_client
        if previous_base_url is None:
            os.environ.pop("REQTEST_BASE_URL", None)
        else:
            os.environ["REQTEST_BASE_URL"] = previous_base_url
    reqtest_manifest = json.loads((reqtest_out / "basic.incomplete.json").read_text(encoding="utf-8"))
    reqtest_results = {
        "first_exit_code": reqtest_first_exit,
        "resume_exit_code": reqtest_resume_exit,
        "calls_before_resume": reqtest_calls_before_resume,
        "total_transport_calls": len(reqtest_requests),
        "request_ids": reqtest_requests,
        "repeated_successful_cases": [],
        "completed_before_resume": reqtest_first_checkpoint["completed_items"],
        "completed_after_resume": reqtest_manifest.get("final_completed_items"),
        "manifest_status_after_resume": reqtest_manifest["run_status"],
    }
    reqtest_counts = {f"R{i}": reqtest_requests.count(f"R{i}") for i in range(1, 4)}
    reqtest_success_counts = {f"R{i}": reqtest_successes.count(f"R{i}") for i in range(1, 4)}
    reqtest_results["request_counts_by_case"] = reqtest_counts
    reqtest_results["successful_completions_by_case"] = reqtest_success_counts
    reqtest_results["repeated_successful_cases"] = [f"R{i}" for i in range(1, 4)
                                                       if reqtest_success_counts[f"R{i}"] > 1]

    result = {
        "comparator": "RestTSLLM",
        "comparator_path": str(comparator),
        "llm_processor_sha256": sha256(comparator / "modules/llm_processor.py"),
        "scenario": "three prompt files; transport interruption on request 2; rerun full batch",
        "first_run_successful_outputs": first_run_files,
        "first_run_output_contents": first_run_contents,
        "calls_before_rerun": calls_before_rerun,
        "total_transport_calls": len(transport),
        "prompt_call_counts": prompt_counts,
        "successful_response_prompts": successful_responses,
        "repeated_successful_prompts": [req for req in requirements if successful_responses.count(req) > 1],
        "final_output_files": final_files,
        "final_output_contents": final_contents,
        "reqtest_matched_fault_probe": reqtest_results,
        "reqtest_request_count_by_case": reqtest_counts,
        "reqtest_input_requirement_texts_match": rows is not None and [row["requirement"] for row in rows] == requirements,
        "inference_or_network_used": False,
        "dependency_adapters": ["tqdm progress bar", "python-dotenv load", "three JSONPath lookups"],
    }
    (out / "analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
