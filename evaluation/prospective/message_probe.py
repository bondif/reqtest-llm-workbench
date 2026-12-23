"""Post hoc specificity check on all T4 outputs, outside the planned denominator."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--image", default="reqtest-prospective:local")
    p.add_argument("--worker", action="store_true")
    args = p.parse_args()
    if not args.worker:
        root = HERE.parents[1]
        args.out.mkdir(parents=True, exist_ok=True)
        subprocess.run(["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
                        "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp:rw,size=128m",
                        "--pids-limit", "128", "--memory", "1g", "--user", "65534:65534", "-e", "PYTHONPATH=/pkg",
                        "-v", str(root/"reqtest")+":/pkg/reqtest:ro", "-v", str(HERE)+":/experiment:ro",
                        "-v", str(root/"results/prospective-diagnostic/generations")+":/generations:ro",
                        "-v", str(args.out.resolve())+":/output", args.image, "python",
                        "/experiment/message_probe.py", "--worker", "--out", "/output"], check=True)
        return
    import runner
    case = next(c for c in runner.CASES["cases"] if c["id"] == "T4")
    mutant = dict(id="T4-id-outside-message", old=case["mutants"][1]["old"],
                  new="api.abort(404, 'Missing item', request_id=todo_id)")
    case = dict(case, mutants=[mutant])
    paths = sorted(Path("/generations").glob("T4-*.json"))
    assert len(paths) == 48
    for path in [None] + paths:
        target = args.out/(path.name if path else "calibration.json")
        if target.exists():
            continue
        source = json.loads(path.read_text(encoding="utf8"))["source"] if path else runner.reference_source(case)
        row, _ = runner.evaluate(case, source)
        if path is None:
            assert row["reference"]["strict_pass"] and row["mutants"][0]["assertion_failure"]
        runner.atomic_json(target, dict(**row, id=target.stem, variant=mutant,
                                        source_sha256=hashlib.sha256(source.encode()).hexdigest()))


if __name__ == "__main__":
    main()
