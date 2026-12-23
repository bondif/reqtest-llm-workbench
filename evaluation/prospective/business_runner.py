"""Run the authored FastAPI benchmarks with the original offline pytest instrumentation."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from business_cases import build

HERE = Path(__file__).resolve().parent


def container(out, mode, workers, image):
    root = HERE.parents[1]
    dest = out if mode == "calibrate" else out/mode
    dest.mkdir(parents=True, exist_ok=True)
    if mode != "calibrate" and not (out/"generations").is_dir():
        raise SystemExit("Missing generations")
    cmd = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
           "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp:rw,size=128m",
           "--pids-limit", "128", "--memory", "1g", "--user", "65534:65534", "-e", "PYTHONPATH=/pkg",
           "-v", str(root/"reqtest")+":/pkg/reqtest:ro", "-v", str(HERE)+":/experiment:ro",
           "-v", str(dest)+":/output"]
    if mode != "calibrate":
        cmd.extend(["-v", str(out/"generations")+":/generations:ro"])
    cmd.extend([image, "python", "/experiment/business_runner.py", mode, "--out", "/output",
                "--workers", str(workers)])
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda i: subprocess.run(cmd+["--worker", str(i)], check=True), range(workers)))


def execute(out, mode, workers, worker):
    import runner
    import per_test_sensitivity as replay
    dataset = build()
    cases = {c["id"]: c for c in dataset["cases"]}
    # Route both services through the frozen FastAPI launch branch.
    def load_app(case, mutant=None):
        path = HERE/(cases[case["id"]]["service"]+".py")
        src = path.read_text(encoding="utf8")
        return src if not mutant else src.replace(mutant["old"], mutant["new"], 1)
    runner.application_source = load_app
    if mode == "calibrate":
        rows, schemas = [], {}
        for cid, c in cases.items():
            ref = runner.reference_source(c)
            row, schema = runner.evaluate(dict(c, service="fastapi_items"), ref)
            row["service"] = c["service"]
            assert row["reference"]["strict_pass"] and row["reference"]["assertion_observed"], row
            assert row["mutants"][0]["assertion_failure"], row
            rows.append(row)
            schemas[c["service"]] = schema
            print(cid, "calibrated", flush=True)
        runner.atomic_json(out/"business.json", dataset)
        runner.atomic_json(out/"calibration.json", dict(rows=rows, schemas=schemas))
        return
    for path in sorted(Path("/generations").glob("*.json")):
        if int(hashlib.sha256(path.stem.encode()).hexdigest()[:8], 16) % workers != worker:
            continue
        record = json.loads(path.read_text(encoding="utf8"))
        case = dict(cases[record["case_id"]], service="fastapi_items")
        target = out/path.name
        digest = hashlib.sha256(record["source"].encode()).hexdigest()
        if target.exists():
            assert json.loads(target.read_text())["source_sha256"] == digest
            continue
        if mode == "executions":
            row, _ = runner.evaluate(case, record["source"])
        else:
            row = replay.evaluate(case, record)
        row.update({k: record[k] for k in ("id", "strategy", "model", "wording", "service", "repeat",
                                          "generation_status", "prompt_sha256")})
        row["source_sha256"] = digest
        runner.atomic_json(target, row)
        print(mode, path.stem, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["calibrate", "executions", "replay"])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--image", default="reqtest-prospective:local")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--worker", type=int)
    a = p.parse_args()
    n = 1 if a.mode == "calibrate" else a.workers
    if n < 1:
        p.error("Need positive workers")
    if a.worker is None:
        container(a.out.resolve(), a.mode, n, a.image)
    else:
        execute(a.out, a.mode, n, a.worker)
