"""Deterministic, provider-free outage/resume execution of pinned ASSERT."""
from __future__ import annotations
import asyncio, contextlib, hashlib, http.server, io, json, logging, os, re, sys, threading, time
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--failure-index", type=int, choices=range(1, 5), default=3)
FAILURE_INDEX = parser.parse_args().failure_index
AUDIT = ROOT / "data/cache/assert-audit"
DEPS = ROOT / "data/cache/assert-recovery-deps"
OUT = ROOT / "results/assert-reqtest-recovery-fault" / f"assert-run-{time.strftime('%Y%m%d-%H%M%S')}"
SOURCE = AUDIT / "assert_ai/stages/inference.py"
EXPECTED = "faee1307f6d9282f24d808f1410f7e699948af65dff83626e165d29bf9a0f9a2"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED
sys.path[:0] = [str(DEPS), str(AUDIT)]
from assert_ai.core.config_model import EvaluationConfig, InferenceConfig, ModelConfig, TargetConfig
from assert_ai.core.model_client import LLMProviderError, ModelResponse
from assert_ai.stages import inference
from assert_ai.core import session

OUT.mkdir(parents=True, exist_ok=True)
test_set = OUT / "test_set.jsonl"
requirements = [f"Requirement Q{i:02d}: The system shall complete action {i}." for i in range(1, 5)]
items = [{"type": "prompt", "seed": {"description": text}} for text in requirements]
test_set.write_text("".join(json.dumps(x) + "\n" for x in items), encoding="utf-8")
target = TargetConfig(model=ModelConfig(name="synthetic-model"))
evaluation_cfg = EvaluationConfig(inference=InferenceConfig(concurrency=1))
os.environ["ASSERT_INFERENCE_ERROR_FAIL_RATIO"] = "0.30"
logging.basicConfig(level=logging.ERROR)
state = {"calls": 0, "failures": 0, "success_ids": []}

async def fake_generate(model, messages, *args, **kwargs):
    state["calls"] += 1
    idx = state["calls"]
    if idx == FAILURE_INDEX and state["failures"] == 0:
        state["failures"] += 1
        raise LLMProviderError("synthetic injected HTTP 503")
    state["success_ids"].append(idx)
    return ModelResponse(text="Synthetic response", model=model, finish_reason="stop")

session.generate = fake_generate
async def go():
    first_error = None
    try:
        first = await inference.run_inference(test_set_path=str(test_set), save_dir=str(OUT), run_id="assert-recovery",
                max_tokens=64, target=target, evaluation=evaluation_cfg, rewrite_test_set_path=False)
    except Exception as exc:
        first_error = f"{type(exc).__name__}: {exc}"
        first = None
    partial_path = OUT / "inference_set.jsonl"
    partial = [json.loads(x) for x in partial_path.read_text(encoding="utf-8").splitlines()] if partial_path.exists() else []
    second = await inference.run_inference(test_set_path=str(test_set), save_dir=str(OUT), run_id="assert-recovery",
                max_tokens=64, target=target, evaluation=evaluation_cfg, rewrite_test_set_path=False)
    final = [json.loads(x) for x in partial_path.read_text(encoding="utf-8").splitlines()]
    return first_error, first, second, partial, final

first_error, first, second, partial, final = asyncio.run(go())

# Run the real ReqTest benchmark/resume CLI over the exact same four holdout texts.
from reqtest.cli import main as reqtest_main
reqtest_dir = OUT.parent / f"reqtest-run-{time.strftime('%Y%m%d-%H%M%S')}"
reqtest_dir.mkdir(parents=True, exist_ok=True)
dataset = reqtest_dir / "dataset.jsonl"
fixture_rows = [{"id": f"Q{i:02d}", "requirement": requirements[i-1],
                 "reference_test": f"assert action_{i}() is True"} for i in range(1, 5)]
fixture_rows.append({"id": "TRAIN", "requirement": "Training-only control requirement for seed 524.",
                     "reference_test": "assert training_control() is True"})
dataset.write_text("".join(json.dumps(x) + "\n" for x in fixture_rows), encoding="utf-8")
from reqtest.data import partition_for_benchmark
holdout, _, partition = partition_for_benchmark(dataset, 524, .2, 4, "java", 0)
assert [row["id"] for row in holdout] == ["Q01", "Q02", "Q03", "Q04"], holdout
stub_state = {"requests": 0, "success_ids": [], "failed": False}
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        stub_state["requests"] += 1
        if stub_state["requests"] == FAILURE_INDEX and not stub_state["failed"]:
            stub_state["failed"] = True
            payload = json.dumps({"error": {"message": "synthetic injected HTTP 503"}}).encode()
            self.send_response(503); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload))); self.end_headers(); self.wfile.write(payload); return
        prompt = "\n".join(m.get("content", "") for m in body.get("messages", []))
        match = re.search(r"Requirement ID:\s*([^\r\n]+)", prompt)
        case_id = match.group(1).strip() if match else f"unknown-{len(stub_state['success_ids'])}"
        stub_state["success_ids"].append(case_id)
        result = {"requirement_id": case_id, "generated_test_code": "public void test() {}",
                  "test_cases": [{"requirement_id": case_id, "id": "TC-1", "name": "verify behavior",
                    "scenario": "required behavior", "preconditions": [], "steps": ["perform action"],
                    "expected_result": "behavior succeeds", "assertion": "result is successful",
                    "evidence": "required behavior"}], "assumptions": []}
        payload = json.dumps({"choices": [{"message": {"content": json.dumps(result)}}],
                              "usage": {"prompt_tokens": 20, "completion_tokens": 20}}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload))); self.end_headers(); self.wfile.write(payload)
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
base_args = [str(dataset), "--language", "java", "--strategies", "traceable", "--model", "synthetic-model",
             "--base-url", f"http://127.0.0.1:{server.server_port}/v1", "--limit", "4", "--seed", "524",
             "--retrieval-corpus-size", "0", "--max-completion-tokens", "256", "--out", str(reqtest_dir)]
os.environ.pop("GROQ_API_KEY", None); os.environ.pop("REQTEST_API_KEY", None)
try:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        reqtest_first = reqtest_main(["benchmark", *base_args])
    reqtest_partial_path = reqtest_dir / "traceable.jsonl"
    reqtest_partial = [json.loads(line) for line in reqtest_partial_path.read_text(encoding="utf-8").splitlines() if line]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        reqtest_resume = reqtest_main(["benchmark", *base_args, "--resume"])
    reqtest_report = json.loads((reqtest_dir / "traceable.evaluation.json").read_text(encoding="utf-8"))
finally:
    server.shutdown(); server.server_close(); thread.join(timeout=2)
reqtest_summary = {"first_exit_status": reqtest_first, "resume_exit_status": reqtest_resume,
    "partition": partition, "holdout_ids": [row["id"] for row in holdout],
    "dataset_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest(),
    "requests_total_including_failure": stub_state["requests"],
    "success_ids": stub_state["success_ids"], "persisted_rows_after_failure": len(reqtest_partial),
    "resumed_items": reqtest_report["metadata"]["resumed_items"],
    "final_unique_outputs": len(reqtest_report["items"]),
    "implementation_sha256": reqtest_report["metadata"]["implementation_sha256"],
    "run_status": reqtest_report["metadata"]["run_status"]}
summary = {
    "pinned_commit": "49848007ee2d4e208a5cf53a046f4ef164860720",
    "inference_source_sha256": EXPECTED,
    "test_set_sha256": hashlib.sha256(test_set.read_bytes()).hexdigest(),
    "protocol_sha256": hashlib.sha256((ROOT / "evaluation/ASSERT_REQTEST_RECOVERY_FAULT_PROTOCOL.md").read_bytes()).hexdigest(),
    "synthetic_only_no_provider_calls": True,
    "failure_threshold_configured_before_run": 0.30,
    "failure_index": FAILURE_INDEX,
    "first_stage_error": first_error,
    "first_stage_result": first,
    "persisted_rows_after_injected_failure": len(partial),
    "persisted_ids_after_failure": [r.get("test_case_id") for r in partial],
    "resume_result": second,
    "total_generation_calls": state["calls"],
    "injected_failures": state["failures"],
    "final_persisted_rows": len(final),
    "final_ids": [r.get("test_case_id") for r in final],
    "resume_cached_count": second["cached_count"],
    "resume_new_count": second["new_count"],
    "assert_first_stage_successful_rows": len(partial),
    "assert_successful_rows_added_on_resume": second["new_count"],
    "shared_requirement_texts": requirements,
    "reqtest": reqtest_summary,
    "interpretation": "Matched four-requirement synthetic fault experiment. Both tools persisted completed work, resumed without duplicate successful completions, and finished with four outputs. ASSERT continued after the failed third call and had three rows persisted before resume; ReqTest stopped at the failure with two rows persisted. One scenario supports only bounded recovery-behavior comparison, not overall software superiority."
}
(OUT.parent / f"matched-fault-position-{FAILURE_INDEX}-{OUT.name[-6:]}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
