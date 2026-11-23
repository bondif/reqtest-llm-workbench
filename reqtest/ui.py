"""Local browser workbench for ReqTest's existing CLI workflows."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import webbrowser

from .data import LANGUAGES, load_records

ROOT = Path(__file__).resolve().parent.parent
WEB = Path(__file__).resolve().parent / "web"
JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()
DATA_EXT = {".jsonl", ".ndjson", ".json", ".csv", ".parquet", ".pq"}


def _within_root(raw: str) -> Path:
    path = (ROOT / raw).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Choose a file inside the ReqTest workspace")
    return path


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _files():
    datasets = []
    outputs = []
    reports = []
    for base in (ROOT / "data", ROOT / "results"):
        if not base.exists():
            continue
        for folder, dirs, names in os.walk(base):
            dirs[:] = [d for d in dirs if d not in {"node_modules", ".git", "__pycache__"}]
            if base.name == "data":
                dirs[:] = ["cache"] if Path(folder) == base and "cache" in dirs else []
            for name in names:
                path = Path(folder) / name
                rel = _rel(path)
                if name.endswith(".evaluation.json"):
                    reports.append(rel)
                elif path.suffix.lower() in DATA_EXT:
                    if rel.startswith("data/cache/req2test") and path.suffix.lower() in DATA_EXT:
                        datasets.append(rel)
                    elif path.suffix.lower() == ".jsonl" and (rel.startswith("results/") or name.startswith("mock_")):
                        try:
                            with path.open(encoding="utf-8") as stream:
                                first = json.loads(stream.readline())
                            if isinstance(first, dict) and {"id", "requirement", "raw_output"} <= first.keys():
                                outputs.append(rel)
                        except (OSError, UnicodeError, json.JSONDecodeError):
                            pass
    return {"datasets": sorted(datasets), "outputs": sorted(outputs, key=lambda p: (p.startswith("data/"), p)),
            "reports": sorted(reports)}


def _job(command: list[str], output: str) -> str:
    job_id = uuid.uuid4().hex[:12]
    with JOBS_LOCK:
        JOBS[job_id] = {"id": job_id, "status": "queued", "output": output, "command": command[3:]}

    def run():
        with JOBS_LOCK:
            JOBS[job_id]["status"] = "running"
        try:
            result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, encoding="utf-8", errors="replace")
            with JOBS_LOCK:
                JOBS[job_id].update(status="complete" if result.returncode == 0 else "failed",
                                    stdout=result.stdout[-12000:], stderr=result.stderr[-12000:])
        except Exception as exc:
            with JOBS_LOCK:
                JOBS[job_id].update(status="failed", stderr=str(exc))

    threading.Thread(target=run, daemon=True).start()
    return job_id


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Keep detached local servers independent of the launch terminal.
        pass

    def _send(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _static(self, path):
        filename = {"/": "index.html", "/app.css": "app.css", "/app.js": "app.js"}.get(path)
        if not filename:
            return self._send({"error": "Not found"}, 404)
        body = (WEB / filename).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", {"index.html": "text/html", "app.css": "text/css", "app.js": "text/javascript"}[filename] + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        try:
            if url.path == "/api/files":
                return self._send(_files())
            if url.path == "/api/dataset":
                path = _within_root(query.get("path", [""])[0])
                if not path.is_file() or path.suffix.lower() not in DATA_EXT:
                    raise ValueError("Dataset file not found")
                rows = load_records(path, 100)
                return self._send({"path": _rel(path), "preview_count": len(rows), "rows": [
                    {"id": row["id"], "requirement": row["requirement"], "fields": sorted(row)} for row in rows]})
            if url.path == "/api/report":
                path = _within_root(query.get("path", [""])[0])
                if not path.is_file() or not path.name.endswith(".evaluation.json"):
                    raise ValueError("Evaluation report not found")
                report = json.loads(path.read_text(encoding="utf-8"))
                items = report.get("items", [])
                return self._send({"path": _rel(path), "summary": report.get("summary", {}),
                                   "metadata": report.get("metadata", {}), "count": len(items),
                                   "items": [{"id": r.get("id"), "requirement": r.get("requirement", ""),
                                              "strategy": r.get("strategy", ""), "metrics": r.get("metrics", {})}
                                             for r in items[:100]]})
            if url.path == "/api/output":
                path = _within_root(query.get("path", [""])[0])
                if not path.is_file() or path.suffix.lower() != ".jsonl":
                    raise ValueError("Generated output file not found")
                items = []
                with path.open(encoding="utf-8") as stream:
                    for line in stream:
                        if line.strip():
                            row = json.loads(line)
                            if not {"id", "requirement", "raw_output"} <= row.keys():
                                raise ValueError("This file is not a ReqTest generation artifact")
                            items.append({key: row.get(key) for key in ("id", "requirement", "strategy", "language", "raw_output")})
                        if len(items) >= 20:
                            break
                return self._send({"path": _rel(path), "items": items})
            if url.path == "/api/comparison":
                path = _within_root(query.get("path", [""])[0])
                if not path.is_file() or path.parent != ROOT / "results" / "ui" or not path.name.startswith("comparison-"):
                    raise ValueError("Comparison report not found")
                return self._send(json.loads(path.read_text(encoding="utf-8")))
            if url.path.startswith("/api/jobs/"):
                with JOBS_LOCK:
                    job = JOBS.get(url.path.rsplit("/", 1)[-1])
                    return self._send(dict(job) if job else {"error": "Job not found"}, 200 if job else 404)
            return self._static(url.path)
        except (ValueError, OSError, json.JSONDecodeError, RuntimeError) as exc:
            self._send({"error": str(exc)}, 400)

    def do_POST(self):
        if self.path != "/api/run":
            return self._send({"error": "Not found"}, 404)
        try:
            origin = self.headers.get("Origin")
            if origin and origin not in {f"http://{self.headers.get('Host')}", f"https://{self.headers.get('Host')}"}:
                raise ValueError("Requests must come from this local workbench")
            if int(self.headers.get("Content-Length", "0")) > 32768:
                raise ValueError("Request too large")
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            action = data.get("action")
            suffix = uuid.uuid4().hex[:8]
            outdir = ROOT / "results" / "ui"
            outdir.mkdir(parents=True, exist_ok=True)
            command = [sys.executable, "-m", "reqtest"]
            if action == "generate":
                path = _within_root(str(data.get("dataset", "")))
                if not path.is_file() or path.suffix.lower() not in DATA_EXT:
                    raise ValueError("Choose a dataset")
                strategy = str(data.get("strategy", "traceable"))
                language = str(data.get("language", "java"))
                model = str(data.get("model", "openai/gpt-oss-20b"))
                limit = int(data.get("limit", 1))
                if strategy not in {"basic", "traceable", "cot", "rag", "contract", "ghl"} or language not in LANGUAGES:
                    raise ValueError("Invalid generation settings")
                if model not in {"openai/gpt-oss-20b", "openai/gpt-oss-120b"} or not 1 <= limit <= 20:
                    raise ValueError("Choose a supported Groq model and 1 to 20 requirements")
                if not os.getenv("GROQ_API_KEY"):
                    raise ValueError("GROQ_API_KEY is not set")
                output = _rel(outdir / f"generation-{suffix}.jsonl")
                command += ["generate", str(path), "--strategy", strategy, "--language", language,
                            "--model", model, "--base-url", "https://api.groq.com/openai/v1",
                            "--limit", str(limit), "--max-cost-usd", "20", "--max-completion-tokens", "2048", "--out", output]
                if strategy == "rag":
                    corpus = _within_root(str(data.get("corpus", "")))
                    if not corpus.is_file() or corpus.suffix.lower() not in DATA_EXT:
                        raise ValueError("RAG needs a separate corpus file")
                    command += ["--corpus", str(corpus)]
            elif action == "evaluate":
                path = _within_root(str(data.get("outputs", "")))
                if not path.is_file() or path.suffix.lower() != ".jsonl":
                    raise ValueError("Choose saved JSONL outputs")
                output = _rel(outdir / f"evaluation-{suffix}.evaluation.json")
                command += ["evaluate", str(path), "--out", output]
            elif action == "compare":
                a = _within_root(str(data.get("report_a", "")))
                b = _within_root(str(data.get("report_b", "")))
                if not all(p.is_file() and p.name.endswith(".evaluation.json") for p in (a, b)):
                    raise ValueError("Choose two evaluation reports")
                output = _rel(outdir / f"comparison-{suffix}.json")
                command += ["compare", str(a), str(b), "--bootstrap", "1000", "--out", output]
            else:
                raise ValueError("Unknown action")
            self._send({"job": _job(command, output)})
        except (ValueError, OSError, TypeError, json.JSONDecodeError) as exc:
            self._send({"error": str(exc)}, 400)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the local ReqTest web workbench")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    url = f"http://{args.host}:{server.server_port}"
    print(f"ReqTest UI: {url}", flush=True)
    if not args.no_browser:
        threading.Timer(0.3, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
