"""Replay archived code to quantify a post hoc, matched-node gate sensitivity."""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

if len(Path(__file__).resolve().parents) > 2:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from runner import CASES, HERE, atomic_json, service, source_evidence

ROOT = HERE.parents[1] if len(HERE.parents)>1 else None


def capture(case, source, mutant=None):
    static = source_evidence(source, case["id"])
    if not static["syntax_valid"]:
        return {"status": "invalid_source", "nodes": {}, "returncode": None}
    with tempfile.TemporaryDirectory(prefix="reqtest-node-") as directory:
        work = Path(directory)
        path = work / "test_generated.py"
        path.write_text(source, encoding="utf-8")
        evidence_path = work / "nodes.json"
        env = os.environ.copy()
        env.update(REQTEST_TEST_SOURCE=str(path), REQTEST_CAPTURE_PATH=str(evidence_path),
                   PYTHONPATH=str(HERE), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        try:
            with service(case, mutant, work):
                result = subprocess.run(
                    [sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "node_capture",
                     "-p", "no:cacheprovider", str(path)], cwd=work, env=env, capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=15)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "nodes": {}, "returncode": None}
        except RuntimeError as exc:
            return {"status": "service_error", "nodes": {}, "error": str(exc), "returncode": None}
        if not evidence_path.is_file():
            return {"status": "capture_missing", "nodes": {}, "returncode": result.returncode,
                    "output": (result.stdout+result.stderr)[-12000:]}
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
        nodes = defaultdict(dict)
        for report in evidence["reports"]:
            nodes[report["nodeid"]][report["when"]] = report
        sites = set(static["assertion_sites"])
        for node, phases in nodes.items():
            reached = set(evidence["lines_by_node"].get(node, []))
            phases["assertion_lines"] = sorted(reached & sites)
        return {"status":"captured", "nodes":dict(nodes), "collected":evidence["collected"],
                "returncode":result.returncode, "output":(result.stdout+result.stderr)[-12000:]}


def eligible_nodes(reference):
    eligible = []
    for node, phases in reference["nodes"].items():
        if all(phases.get(phase, {}).get("outcome") == "passed"
               and not phases[phase]["wasxfail"] for phase in ("setup", "call", "teardown")) and phases["assertion_lines"]:
            eligible.append(node)
    return sorted(eligible)


def evaluate(case, record):
    code = record["source"]
    ref = capture(case, code)
    eligible = eligible_nodes(ref)
    outcomes = []
    if eligible:
        for mutant in case["mutants"]:
            run = capture(case, code, mutant)
            detected = [node for node in eligible
                        if run["nodes"].get(node, {}).get("call", {}).get("assertion_exception")
                        and run["nodes"][node]["call"]["outcome"] == "failed"
                        and not run["nodes"][node]["call"]["wasxfail"]]
            outcomes.append({"mutant_id":mutant["id"], "evidence":run, "detecting_nodes":detected})
    return {"id":record["id"], "case_id":case["id"], "source_sha256":hashlib.sha256(code.encode()).hexdigest(),
            "reference":ref, "eligible_nodes":eligible, "mutants":outcomes,
            "listed_mutants":len(case["mutants"])}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--generations", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--worker", type=int)
    p.add_argument("--image", default="reqtest-prospective:local")
    args = p.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.worker is None:
        command = ["docker","run","--rm","--network","none","--cap-drop","ALL","--security-opt","no-new-privileges",
                   "--read-only","--tmpfs","/tmp:rw,size=128m","--pids-limit","128","--memory","1g",
                   "--user","65534:65534","-e","PYTHONPATH=/pkg",
                   "-v",str(ROOT/"reqtest")+":/pkg/reqtest:ro","-v",str(HERE)+":/experiment:ro",
                   "-v",str(args.generations.resolve())+":/generations:ro","-v",str(out)+":/output",
                   args.image,"python","/experiment/per_test_sensitivity.py","--generations","/generations",
                   "--out","/output","--workers",str(args.workers)]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(lambda i:subprocess.run(command+["--worker",str(i)],check=True), range(args.workers)))
    else:
        cases = {c["id"]:c for c in CASES["cases"]}
        for path in sorted(args.generations.glob("*.json")):
            if int(hashlib.sha256(path.stem.encode()).hexdigest()[:8],16)%args.workers!=args.worker:
                continue
            target=out/path.name
            if target.exists():
                continue
            record=json.loads(path.read_text(encoding="utf-8"))
            row=evaluate(cases[record["case_id"]],record)
            atomic_json(target,row)
            print(record["id"],len(row["eligible_nodes"]),flush=True)


if __name__=="__main__":
    main()
