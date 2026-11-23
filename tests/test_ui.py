"""Offline browser API checks for the local workbench."""
from __future__ import annotations

import json
from pathlib import Path
import threading
import time
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from reqtest.ui import Handler


def test_ui_serves_records_and_evaluates_saved_output():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    output_path = None

    def get(path):
        with urlopen(base + path) as response:
            return json.load(response)

    try:
        with urlopen(base) as response:
            assert b"ReqTest workbench" in response.read()
        files = get("/api/files")
        assert "data/cache/req2test-demo.json" in files["datasets"]
        preview = get("/api/dataset?path=data%2Fcache%2Freq2test-demo.json")
        assert preview["rows"] and preview["rows"][0]["requirement"]
        generated = get("/api/output?path=data%2Fcache%2Fmock_traceable.jsonl")
        assert generated["items"][0]["raw_output"]
        request = Request(base + "/api/run", data=json.dumps({
            "action": "evaluate", "outputs": "data/cache/mock_traceable.jsonl"
        }).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            job_id = json.load(response)["job"]
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            job = get(f"/api/jobs/{job_id}")
            if job["status"] in {"complete", "failed"}:
                break
            time.sleep(.05)
        assert job["status"] == "complete", job.get("stderr")
        output_path = Path(job["output"])
        report = get("/api/report?path=" + job["output"].replace("/", "%2F"))
        assert report["summary"]["n"] == 4
        bad_origin = Request(base + "/api/run", data=b'{}', headers={"Origin": "https://example.org"}, method="POST")
        try:
            urlopen(bad_origin)
        except HTTPError as exc:
            assert exc.code == 400
        else:
            raise AssertionError("Cross-origin run request was accepted")
        try:
            get("/api/dataset?path=..%2F..%2Fsecret.json")
        except HTTPError as exc:
            assert exc.code == 400
        else:
            raise AssertionError("Path traversal was accepted")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
        if output_path is not None:
            output_path.unlink(missing_ok=True)
