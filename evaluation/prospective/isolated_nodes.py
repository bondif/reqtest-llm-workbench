"""Recheck the additional matched detections, one pytest identity per fresh service."""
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

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def selected(results):
    studies = load(results/"extensions/analysis.json")
    for study, replay, source in [
            ("original", "supplementary-evidence/per-test-replay", "prospective-diagnostic"),
            ("business", "extensions/business/replay", "extensions/business")]:
        for row in studies[study]["rows"]:
            if row["strict"] or not row["matched"]:
                continue
            name = row["id"]+".json"
            record = load(results/replay/name)
            code = load(results/source/"generations"/name)["source"]
            assert record["source_sha256"] == sha(code)
            nodes = defaultdict(list)
            for m in record["mutants"]:
                for node in m["detecting_nodes"]:
                    assert node in record["eligible_nodes"] and node.startswith("test_generated.py::")
                    nodes[node].append(m["mutant_id"])
            assert len(set(m for ms in nodes.values() for m in ms)) == row["matched"]
            for node, mutants in sorted(nodes.items()):
                yield dict(study=study, suite=row["id"], case_id=row["case_id"], node=node,
                           source_sha256=sha(code), mutants=mutants), code


def capture(case, node, code, mutant):
    import runner
    sites = set(runner.source_evidence(code, case["id"])["assertion_sites"])
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        path = work/"test_generated.py"
        path.write_text(code, encoding="utf8")
        report = work/"capture.json"
        env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONPATH=str(HERE),
                   REQTEST_TEST_SOURCE=str(path), REQTEST_CAPTURE_PATH=str(report))
        with runner.service(case, mutant, work):
            done = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short",
                                   "-p", "node_capture", "-p", "no:cacheprovider", node],
                                  cwd=work, env=env, timeout=15, text=True, capture_output=True)
        raw = load(report)
        assert raw["collected"] == 1 and {p["nodeid"] for p in raw["reports"]} == {node}
        phases = {r["when"]: r for r in raw["reports"]}
        return dict(exit=done.returncode, phases=phases, lines=sorted(sites & set(raw["lines_by_node"].get(node, []))),
                    output=(done.stdout+done.stderr)[-6000:])


def passed(ref):
    return bool(ref["exit"] == 0 and ref["lines"] and all(
        ref["phases"].get(k, {}).get("outcome") == "passed" and not ref["phases"][k]["wasxfail"]
        for k in ("setup", "call", "teardown")))


def detected(run):
    call = run["phases"].get("call", {})
    return bool(call.get("outcome") == "failed" and call["assertion_exception"] and not call["wasxfail"])


def worker(args):
    import runner
    from business_cases import build
    cases = {c["id"]:c for c in runner.CASES["cases"] + build()["cases"]}
    original = runner.application_source

    def app(case, mutant):
        service = cases[case["id"]]["service"]
        if service not in ("warehouse", "library"):
            return original(case, mutant)
        text = (HERE/(service+".py")).read_text(encoding="utf8")
        return text if not mutant else text.replace(mutant["old"], mutant["new"], 1)

    runner.application_source = app
    for i, (item, code) in enumerate(selected(Path("/results"))):
        if i % args.workers != args.worker:
            continue
        case = cases[item["case_id"]]
        if item["study"] == "business":
            case = dict(case, service="fastapi_items")
        variants = {m["id"]:m for m in case["mutants"]}
        ref = capture(case, item["node"], code, None)
        runs = {m:capture(case, item["node"], code, variants[m]) for m in item["mutants"]} if passed(ref) else {}
        runner.atomic_json(args.out/f"{i:03}.json", dict(**item, reference=ref, variants=runs))
        print(i, item["suite"], passed(ref), sum(map(detected, runs.values())), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--image", default="reqtest-prospective:local")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--worker", type=int)
    args = parser.parse_args()
    if args.worker is not None:
        return worker(args)
    if args.workers < 1 or (args.out.exists() and any(args.out.iterdir())):
        parser.error("Use positive workers and a fresh output directory.")
    root = HERE.parents[1]
    args.out.mkdir(parents=True, exist_ok=True)
    cmd = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp:rw,size=128m",
           "--pids-limit", "128", "--memory", "1g", "--user", "65534:65534", "-e", "PYTHONPATH=/pkg",
           "-v", str(root/"reqtest")+":/pkg/reqtest:ro", "-v", str(HERE)+":/experiment:ro",
           "-v", str(args.out.resolve())+":/output"]
    for directory in ["prospective-diagnostic/generations", "supplementary-evidence/per-test-replay",
                      "extensions/business/generations", "extensions/business/replay", "extensions/analysis.json"]:
        cmd += ["-v", str(root/"results"/directory)+":/results/"+directory+":ro"]
    cmd += [args.image, "python", "/experiment/isolated_nodes.py", "--out", "/output",
            "--workers", str(args.workers)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda i:subprocess.run(cmd+["--worker", str(i)], check=True), range(args.workers)))


if __name__ == "__main__":
    main()
