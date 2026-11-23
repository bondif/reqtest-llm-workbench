"""Execute prepared TestCase-Eval inputs in a separate WSL Bubblewrap sandbox.

The evaluator itself runs in WSL. Every compilation and candidate-program run is
launched in a fresh Bubblewrap namespace with no network and only that
submission's private scratch directory mounted writable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from decimal import Decimal, InvalidOperation, getcontext
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "testcase-eval"
WORK = Path("/tmp/reqtest-testcase-eval")
MAX_CAPTURE = 1024 * 1024
getcontext().prec = 50
PYTHON_LANGS = {"Python 3"}
JAVA_LANGS = {"Java 8", "Java 21"}


def limits(memory_mb: int = 768, cpu_seconds: int = 3) -> None:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
    memory_bytes = memory_mb * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_CAPTURE, MAX_CAPTURE))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def sandbox(command: list[str], cwd: Path, stdin: str | None = None, timeout: float = 5.0,
            memory_mb: int = 768, cpu_seconds: int = 3, writable: bool = True):
    script = 'exec "$@"'
    work_mount = "--bind" if writable else "--ro-bind"
    bwrap = [
        "bwrap", "--unshare-all", "--new-session", "--die-with-parent", "--cap-drop", "ALL",
        "--clearenv", "--ro-bind", "/usr", "/usr", "--ro-bind-try", "/bin", "/bin",
        "--ro-bind-try", "/lib", "/lib", "--ro-bind-try", "/lib64", "/lib64",
        "--proc", "/proc", "--dev", "/dev", "--size", str(128 * 1024 * 1024), "--tmpfs", "/tmp",
        work_mount, str(cwd), "/work", "--chdir", "/work", "--setenv", "PATH", "/usr/bin:/bin",
        "--setenv", "HOME", "/tmp", "--", "/bin/bash", "-lc", script, "reqtest-sandbox", *command,
    ]
    with tempfile.TemporaryFile() as stdout_file, tempfile.TemporaryFile() as stderr_file:
        process = subprocess.Popen(bwrap, stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                                   stdout=stdout_file, stderr=stderr_file,
                                   preexec_fn=(lambda: limits(memory_mb, cpu_seconds)) if os.name != "nt" else None)
        try:
            process.communicate(input=stdin.encode("utf-8") if stdin is not None else None, timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise
        stdout_file.seek(0, os.SEEK_END)
        stdout_size = stdout_file.tell()
        stderr_file.seek(0, os.SEEK_END)
        stderr_size = stderr_file.tell()
        stdout_file.seek(0)
        stderr_file.seek(0)
        stdout = stdout_file.read(MAX_CAPTURE).decode("utf-8", errors="replace")
        stderr = stderr_file.read(min(MAX_CAPTURE, 65536)).decode("utf-8", errors="replace")
        completed = subprocess.CompletedProcess(bwrap, process.returncode, stdout, stderr)
        completed.stdout_truncated = stdout_size >= MAX_CAPTURE
        completed.stderr_truncated = stderr_size > 65536
        return completed


def source_extension(language: str) -> str:
    return ".java" if language in JAVA_LANGS else ".cpp" if language.startswith("C++") else ".py"


def compile_one(record: dict, folder: Path) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    language, code = record["language"], record["source"]
    if language in PYTHON_LANGS or language.startswith("PyPy"):
        filename = "solution.py"
        interpreter = "/usr/bin/python3"
        if language.startswith("PyPy") and shutil.which("pypy3"):
            interpreter = "/usr/bin/pypy3"
        command = [interpreter, "-m", "py_compile", f"/work/{filename}"]
        executable = [interpreter, f"/work/{filename}"]
    elif language in JAVA_LANGS:
        public_class = re.search(r"\bpublic\s+(?:final\s+)?class\s+(\w+)", code)
        class_name = public_class.group(1) if public_class else "Main"
        filename = f"{class_name}.java"
        release = "8" if language == "Java 8" else "21"
        javac = str(Path(shutil.which("javac") or "/usr/bin/javac").resolve())
        java = str(Path(shutil.which("java") or "/usr/bin/java").resolve())
        command = [javac, "-J-XX:+UseSerialGC", "-J-XX:-UseCompressedClassPointers",
                   "-J-XX:ActiveProcessorCount=2", "-J-Xms32m", "-J-Xmx256m",
                   "--release", release, "-encoding", "UTF-8", filename]
        executable = [java, "-XX:+UseSerialGC", "-XX:-UseCompressedClassPointers",
                      "-XX:ActiveProcessorCount=2", "-Xms32m", "-Xmx256m", "-cp", "/work", class_name]
    elif language.startswith("C++"):
        filename = "solution.cpp"
        standard = re.search(r"C\+\+(\d+)", language)
        std = f"c++{standard.group(1)}" if standard else "c++17"
        command = ["/usr/bin/g++", f"-std={std}", "-O2", "-pipe", "-DONLINE_JUDGE", filename, "-o", "solution"]
        executable = ["/work/solution"]
    else:
        return {"compile": "unsupported-language", "reason": language}
    (folder / filename).write_text(code, encoding="utf-8")
    source_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
    marker = folder / ".reqtest-source-sha256"
    artifact = (folder / "solution" if language.startswith("C++") else
                folder / f"{class_name}.class" if language in JAVA_LANGS else
                folder / "__pycache__" / f"solution.{sys.implementation.cache_tag}.pyc")
    if marker.exists() and marker.read_text(encoding="ascii").strip() == source_hash and artifact.exists():
        return {"compile": "ok", "command": executable,
                "memory_limit_mb": 1024 if language in JAVA_LANGS else 768}
    try:
        result = sandbox(command, folder, timeout=30.0, memory_mb=1024 if language in JAVA_LANGS else 768,
                         cpu_seconds=30)
    except subprocess.TimeoutExpired:
        return {"compile": "timeout"}
    if result.returncode:
        return {"compile": "failed", "returncode": result.returncode,
                "stdout": result.stdout[-1200:], "stderr": result.stderr[-1200:]}
    marker.write_text(source_hash, encoding="ascii")
    return {"compile": "ok", "command": executable,
            "memory_limit_mb": 1024 if language in JAVA_LANGS else 768}


def run_one(executable: list[str], folder: Path, candidate: str, memory_mb: int = 768) -> dict:
    started = time.monotonic()
    try:
        result = sandbox(executable, folder, stdin=candidate, timeout=5.0, memory_mb=memory_mb,
                         writable=False)
        status = "output-truncated" if result.stdout_truncated else "ok" if result.returncode == 0 else "runtime-error"
        return {"status": status,
                "returncode": result.returncode, "stdout": result.stdout[-20000:],
                "stderr": result.stderr[-1000:], "wall_seconds": time.monotonic() - started}
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "wall_seconds": time.monotonic() - started}


def equivalent_output(first: str, second: str) -> bool:
    tokens_a, tokens_b = first.split(), second.split()
    if len(tokens_a) != len(tokens_b):
        return False
    bool_tokens = {"yes", "no", "true", "false"}
    for a, b in zip(tokens_a, tokens_b):
        try:
            x, y = Decimal(a), Decimal(b)
        except InvalidOperation:
            aa = a.lower() if a.lower() in bool_tokens else a
            bb = b.lower() if b.lower() in bool_tokens else b
            if aa != bb:
                return False
        else:
            if not x.is_finite() or not y.is_finite() or abs(x - y) > Decimal("1e-12"):
                return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--condition", choices=("direct", "traceable"), required=True)
    parser.add_argument("--smoke", action="store_true", help="verify the sandbox boundary without dataset code")
    args = parser.parse_args()
    if args.smoke:
        folder = WORK / "smoke"
        source = (
            "import os, socket\n"
            "print('workspace_visible=' + str(os.path.exists('/mnt/c/Users/Mohamed/Desktop/softwarex_st_llm_paper')))\n"
            "try:\n open('/usr/local/reqtest-smoke-write','w').write('x')\n print('system_write=allowed')\n"
            "except OSError:\n print('system_write=denied')\n"
            "try:\n socket.create_connection(('1.1.1.1',53),timeout=1)\n print('network=connected')\n"
            "except OSError:\n print('network=denied')\n"
            "try:\n open('/work/solution.py','w').write('changed')\n print('source_write=allowed')\n"
            "except OSError:\n print('source_write=denied')\n"
        )
        comp = compile_one({"submission_id": "smoke", "language": "Python 3", "source": source}, folder)
        if comp.get("compile") != "ok":
            raise SystemExit(json.dumps(comp))
        result = run_one(comp["command"], folder, "", comp.get("memory_limit_mb", 768))
        print(result["stdout"], end="")
        expected = {"workspace_visible=False", "system_write=denied", "network=denied", "source_write=denied"}
        if result["status"] != "ok" or not expected.issubset(set(result["stdout"].splitlines())):
            raise SystemExit("Sandbox isolation probe failed")
        compiler_smokes = [
            ("C++17 (GCC 7-32)", "#include <iostream>\nint main(){int x;std::cin>>x;std::cout<<x+1<<'\\n';}", "41", "42"),
            ("Java 8", "import java.util.*; public class Main { public static void main(String[] a){ Scanner s=new Scanner(System.in); System.out.println(s.nextInt()+1); } }", "41", "42"),
        ]
        for index, (language, code, stdin, expected_output) in enumerate(compiler_smokes):
            folder = WORK / f"smoke-{index}"
            compiled = compile_one({"submission_id": f"smoke-{index}", "language": language, "source": code}, folder)
            if compiled.get("compile") != "ok":
                raise SystemExit(f"{language} compile smoke failed: {compiled}")
            executed = run_one(compiled["command"], folder, stdin, compiled.get("memory_limit_mb", 768))
            if executed["status"] != "ok" or executed["stdout"].strip() != expected_output:
                raise SystemExit(f"{language} execution smoke failed: {executed}")
            print(f"{language}=ok")
        return 0
    WORK.mkdir(parents=True, exist_ok=True)
    data = json.loads((OUT / "local-inputs.json").read_text(encoding="utf-8"))
    generation_path = OUT / f"{args.condition}-generations.jsonl"
    generations = []
    for line in generation_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            if record.get("status") == "complete":
                generations.append(record)
    by_problem: dict[str, list[dict]] = {}
    for item in generations:
        by_problem.setdefault(item["problem_id"], []).append(item)
    submission_by_problem: dict[str, list[dict]] = {}
    for rec in data["submissions"]:
        submission_by_problem.setdefault(rec["problem_id"], []).append(rec)
    compiled: dict[int, dict] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(compile_one, rec, WORK / str(rec["submission_id"])): rec
                   for rec in data["submissions"]}
        for future in as_completed(futures):
            rec = futures[future]
            compiled[int(rec["submission_id"])] = future.result()
    scored = []
    path = OUT / f"{args.condition}-scores.jsonl"
    score_file = path.open("w", encoding="utf-8", buffering=1)
    try:
        for problem_id, candidates in by_problem.items():
            submissions = submission_by_problem.get(problem_id, [])
            accepted = [r for r in submissions if r["kind"] == "right_submission"]
            faulty = [r for r in submissions if r["kind"] == "wrong_submission"]
            for gen in candidates:
                text = gen["candidate_input"]
                if not text.strip() or text.strip() == "ERROR":
                    scored_row = {
                        "problem_id": problem_id, "condition": args.condition,
                        "sample_index": gen["sample_index"],
                        "candidate_sha256": hashlib.sha256(text.encode()).hexdigest(),
                        "valid": False, "invalid_reason": "empty-or-official-error-marker",
                        "reference_output": None,
                        "accepted_run_statuses": [], "faults_attempted": 0,
                        "faults_killed": 0, "fault_results": [],
                    }
                    scored.append(scored_row)
                    score_file.write(json.dumps(scored_row) + "\n")
                    continue
                accepted_results = [run_one(compiled[int(r["submission_id"])].get("command", []),
                                            WORK / str(r["submission_id"]), text,
                                            compiled[int(r["submission_id"])].get("memory_limit_mb", 768))
                                    if compiled[int(r["submission_id"])].get("compile") == "ok" else
                                    {"status": "compile-error"} for r in accepted]
                reference_outputs = [x["stdout"] for x in accepted_results if x.get("status") == "ok"]
                reference = None
                if len(reference_outputs) == 1:
                    reference = reference_outputs[0]
                else:
                    for i, first in enumerate(reference_outputs):
                        for second in reference_outputs[i + 1:]:
                            if equivalent_output(first, second):
                                reference = first
                                break
                        if reference is not None:
                            break
                valid = reference is not None
                fault_results = []
                if valid:
                    for r in faulty:
                        comp = compiled[int(r["submission_id"])]
                        result = run_one(comp.get("command", []), WORK / str(r["submission_id"]), text,
                                         comp.get("memory_limit_mb", 768)) if comp.get("compile") == "ok" else {"status": "compile-error"}
                        killed = result["status"] in {"runtime-error", "timeout"}
                        if result["status"] == "ok":
                            killed = not equivalent_output(result.get("stdout", ""), reference)
                        fault_results.append({"submission_id": int(r["submission_id"]), "language": r["language"],
                                              "status": result["status"], "killed": killed})
                scored_row = {
                    "problem_id": problem_id, "condition": args.condition, "sample_index": gen["sample_index"],
                    "candidate_sha256": hashlib.sha256(text.encode()).hexdigest(),
                    "valid": valid, "reference_output": reference,
                    "accepted_run_statuses": [x["status"] for x in accepted_results],
                    "faults_attempted": len(fault_results), "faults_killed": sum(x["killed"] for x in fault_results),
                    "fault_results": fault_results,
                }
                scored.append(scored_row)
                score_file.write(json.dumps(scored_row) + "\n")
            print(f"{args.condition}: scored {problem_id} ({len(candidates)} candidates)", flush=True)
    finally:
        score_file.close()
    print(json.dumps({"condition": args.condition, "generation_count": len(generations),
                      "scored_count": len(scored), "valid_count": sum(x["valid"] for x in scored),
                      "score_file": path.name}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
