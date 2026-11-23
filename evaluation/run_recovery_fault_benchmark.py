"""Run the frozen zero-cost recovery study against pinned Q-REST-at and ReqTest."""
from __future__ import annotations

import collections
import contextlib
import csv
import hashlib
import importlib.util
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import sys
import threading
import time
import types
import urllib.request
import httpx
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "44bfd2526c1d2affac0afb9fe41b52ebcf94583d"
REPO = "Q-REST-at/Q-REST-at"
SOURCE_FILES = ("src/core/rest.py", "src/core/prompt.py", "src/core/model.py", "src/send_data_gpt.py", "requirements.txt", "LICENSE")
CACHE = ROOT / "data/cache/qrest-recovery-fault"
OUT = ROOT / "results/recovery-fault-benchmark"


def fetch_sources():
    sources = {}
    for rel in SOURCE_FILES:
        target = CACHE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{rel}"
            req = urllib.request.Request(url, headers={"User-Agent": "ReqTest-recovery-evaluation"})
            target.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        data = target.read_bytes()
        sources[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)}
    return sources


def load_upstream_rest_class():
    core = CACHE / "src/core"
    package_name = "qrest_pinned_recovery"
    package = types.ModuleType(package_name)
    package.__path__ = [str(core)]
    sys.modules[package_name] = package
    model = types.ModuleType(package_name + ".model")
    model.Session = type("Session", (), {})  # the recovered path never calls local-model functionality
    sys.modules[model.__name__] = model
    module_name = package_name + ".rest"
    spec = importlib.util.spec_from_file_location(module_name, core / "rest.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class UpstreamFakeTransport:
    """Mock HTTPX transport using the actual OpenAI SDK; fail once with HTTP 503."""
    def __init__(self, failure_index=3):
        self.requests = 0
        self.success_ids = []
        self.fail_once = True
        self.index_in_batch = 0
        self.failure_index = failure_index
        self.http_transport = httpx.MockTransport(self.handle)
        self.client = OpenAI(api_key="synthetic-test-placeholder", base_url="https://mock.invalid/v1",
                             http_client=httpx.Client(transport=self.http_transport), max_retries=0)

    def start_batch(self):
        self.index_in_batch = 0

    def handle(self, request):
        self.requests += 1
        current = self.index_in_batch
        self.index_in_batch += 1
        if self.fail_once and current == self.failure_index - 1:
            self.fail_once = False
            return httpx.Response(503, json={"error": {"message": "injected temporary outage"}}, request=request)
        case_id = f"Q{current + 1}"
        self.success_ids.append(case_id)
        response = {"id": f"chatcmpl-{case_id}", "object": "chat.completion", "created": 1,
                    "model": "gpt-3.5-turbo-0125", "system_fingerprint": "fp_3b956da36b",
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": "[]"},
                                 "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12}}
        return httpx.Response(200, json=response, request=request)


def run_pinned_qrest(sources, failure_index=3, run_suffix=""):
    module = load_upstream_rest_class()
    transport = UpstreamFakeTransport(failure_index)
    module.OpenAI = lambda: transport.client
    req_csv = "ID,Feature,Description\n" + "".join(
        f"Q{i},feature {i},requirement {i}\n" for i in range(1, 5))
    test_csv = "ID,Purpose,Test steps\nT1,verify feature,perform the test\n"
    specification = module.RESTSpecification.load_specs_from_str(req_csv, test_csv)
    run_dir = OUT / f"qrest-run-{time.strftime('%Y%m%d-%H%M%S')}-{run_suffix or 'base'}"
    run_dir.mkdir(parents=True)
    path = run_dir / "qrest-res.json"
    transport.start_batch()
    try:
        response = specification.to_gpt("gpt-3.5-turbo-0125")
        # Pinned send_data_gpt.py writes only after to_gpt returns successfully.
        path.write_text(json.dumps(response.as_dict), encoding="utf-8")
    except Exception as exc:
        if getattr(exc, "status_code", None) != 503:
            raise
    persisted_after_failure = path.exists()
    partial_items = 0
    transport.start_batch()
    try:
        response = specification.to_gpt("gpt-3.5-turbo-0125")
        path.write_text(json.dumps(response.as_dict), encoding="utf-8")
    finally:
        transport.client.close()
    payload = json.loads(path.read_text(encoding="utf-8"))
    final_items = len(payload["links"])
    counts = collections.Counter(transport.success_ids)
    summary = {"requests_total_including_failure": transport.requests,
               "successful_completions": len(transport.success_ids),
               "unique_successful_cases": len(counts),
               "duplicate_successful_completions": sum(n - 1 for n in counts.values()),
               "persisted_outputs_after_interruption": partial_items,
               "final_recovered_outputs": final_items,
               "response_payload_written_after_recovery": path.exists(),
               "source_hashes": sources}
    return summary


def valid_case(identifier: str) -> dict:
    return {"requirement_id": identifier, "generated_test_code": "public void test() {}",
            "test_cases": [{"requirement_id": identifier, "id": "TC-1", "name": "verify behavior",
                            "scenario": "required behavior", "preconditions": [], "steps": ["perform action"],
                            "expected_result": "behavior succeeds", "assertion": "result is successful",
                            "evidence": "required behavior"}], "assumptions": []}


def start_reqtest_stub(failure_index=3):
    state = {"requests": 0, "success_ids": [], "failed_once": False}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            return

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            state["requests"] += 1
            if not state["failed_once"] and state["requests"] == failure_index:
                state["failed_once"] = True
                payload = json.dumps({"error": {"message": "injected temporary outage"}}).encode()
                self.send_response(503)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return
            prompt = "\n".join(message.get("content", "") for message in body.get("messages", []))
            match = re.search(r"Requirement ID:\s*([^\r\n]+)", prompt)
            case_id = match.group(1).strip() if match else f"unknown-{len(state['success_ids'])}"
            state["success_ids"].append(case_id)
            response = {"choices": [{"message": {"content": json.dumps(valid_case(case_id))}}],
                        "usage": {"prompt_tokens": 40, "completion_tokens": 35}}
            payload = json.dumps(response).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, state, thread


def run_reqtest(failure_index=3, run_suffix=""):
    from reqtest.cli import main
    fixture = OUT / "fixture.jsonl"
    OUT.mkdir(parents=True, exist_ok=True)
    records = [{"id": f"R{i:02d}", "requirement": f"The system shall perform required action number {i}.",
                "reference_test": f"assert action_{i}() is True"} for i in range(1, 21)]
    fixture.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    run_dir = OUT / f"reqtest-run-{time.strftime('%Y%m%d-%H%M%S')}-{run_suffix or 'base'}"
    server, state, server_thread = start_reqtest_stub(failure_index)
    base_url = f"http://127.0.0.1:{server.server_port}/v1"
    os.environ.pop("GROQ_API_KEY", None)
    os.environ.pop("REQTEST_API_KEY", None)
    args = [str(fixture), "--language", "java", "--strategies", "traceable", "--model", "stub-model",
            "--base-url", base_url, "--limit", "4", "--seed", "4", "--retrieval-corpus-size", "0",
            "--max-completion-tokens", "256", "--out", str(run_dir)]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            first_status = main(["benchmark", *args])
        partial_file = run_dir / "traceable.jsonl"
        partial_manifest = json.loads((run_dir / "traceable.incomplete.json").read_text(encoding="utf-8"))
        persisted_after_failure = sum(1 for line in partial_file.read_text(encoding="utf-8").splitlines() if line.strip())
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            second_status = main(["benchmark", *args, "--resume"])
        final_report = json.loads((run_dir / "traceable.evaluation.json").read_text(encoding="utf-8"))
    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=2)
    counts = collections.Counter(state["success_ids"])
    result = {"first_exit_status": first_status, "resume_exit_status": second_status,
              "injected_failure_requests": 1,
              "requests_total_including_failure": state["requests"],
              "successful_completions": len(state["success_ids"]),
              "unique_successful_cases": len(counts),
              "duplicate_successful_completions": sum(n - 1 for n in counts.values()),
              "persisted_outputs_after_interruption": persisted_after_failure,
              "partial_expected_items": partial_manifest["expected_items"],
              "partial_completed_items": partial_manifest["completed_items"],
              "final_recovered_outputs": len(final_report["items"]),
              "resumed_items": final_report["metadata"]["resumed_items"],
              "final_run_status": final_report["metadata"]["run_status"],
              "success_case_ids": state["success_ids"]}
    return result


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = fetch_sources()
    qrest = run_pinned_qrest(sources)
    reqtest = run_reqtest()
    result = {"protocol": "QREST_REQTEST_RECOVERY_PROTOCOL.md",
              "protocol_deviation_record": "QREST_REQTEST_RECOVERY_DEVIATION.md", "pinned_commit": COMMIT,
              "external_paid_inference": False, "synthetic_completion_unit": True,
              "qrest_at": qrest, "reqtest": reqtest,
              "comparison": {"successful_completions_avoided_by_reqtest":
                             qrest["duplicate_successful_completions"] - reqtest["duplicate_successful_completions"],
                             "relative_replayed_completion_reduction": 1.0 if qrest["duplicate_successful_completions"]
                             and not reqtest["duplicate_successful_completions"] else None},
              "claim_limit": "One pinned source implementation, one interruption position, four test items and a mocked compatible endpoint; operational recoverability only, not API quality, method originality, or universal tool superiority."}
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    q, r = qrest, reqtest
    lines = ["# Fault-injection recovery comparison", "",
             "Frozen protocol: [`QREST_REQTEST_RECOVERY_PROTOCOL.md`](../../evaluation/QREST_REQTEST_RECOVERY_PROTOCOL.md).",
             f"Pinned Q-REST-at commit: `{COMMIT}`. Paid external inference: **No**. Completion units are synthetic.", "",
             "| Metric | Q-REST-at pinned path | ReqTest CLI |", "|---|---:|---:|"]
    fields = (("Requests including injected failure", "requests_total_including_failure"),
              ("Successful completions", "successful_completions"),
              ("Successful duplicate completions on recovery", "duplicate_successful_completions"),
              ("Outputs persisted after interruption", "persisted_outputs_after_interruption"),
              ("Outputs recovered at end", "final_recovered_outputs"))
    for label, key in fields:
        lines.append(f"| {label} | {q[key]} | {r[key]} |")
    lines += ["", f"ReqTest completed resume with exit status {r['resume_exit_status']}, reusing {r['resumed_items']} checkpointed cases. Q-REST-at's first failed batch returned no response object; its pinned caller writes the output only after that call returns, so its two successful prefix responses were not persisted.", "",
              "The tools were exercised on equal-sized four-request batches, but their input cases and success-response schemas were not matched; this is a count-of-work recovery comparison only. The local/mock transports injected the same HTTP 503 status/body. ReqTest avoided repeated successful inference work in this scenario. This bounded operational result does not compare test-link accuracy or prove superiority over other packages. The mock transports do not represent provider billing, rate limits, latency, or production failure frequencies. See the protocol deviation record for fixture and response-schema differences.", ""]
    (OUT / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
