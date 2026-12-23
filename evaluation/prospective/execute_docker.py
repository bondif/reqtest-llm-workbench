"""Run the prospective suite replay in restricted offline Docker containers."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--image", default="reqtest-prospective:local")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--generations", type=Path)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--workers", type=int, default=1)
    args = p.parse_args()
    if args.calibrate == bool(args.generations) or args.workers < 1:
        p.error("Choose exactly one of --calibrate or --generations and use positive workers.")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.generations and args.generations.resolve() == out:
        p.error("Execution outputs must be separate from saved generations.")
    command = ["docker", "run", "--rm", "--network", "none", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges", "--read-only", "--tmpfs", "/tmp:rw,size=128m",
               "--pids-limit", "128", "--memory", "1g", "--user", "65534:65534", "-e", "PYTHONPATH=/pkg",
               "-v", str(ROOT/"reqtest")+":/pkg/reqtest:ro", "-v", str(HERE)+":/experiment:ro",
               "-v", str(out)+":/output"]
    if args.calibrate:
        subprocess.run(command+[args.image,"python","/experiment/runner.py","--calibrate","--out","/output"],check=True)
        return
    source = args.generations.resolve()
    if not source.is_dir():
        p.error("Saved generation directory does not exist.")
    command += ["-v",str(source)+":/generations:ro",args.image,"python","/experiment/runner.py",
                "--generations","/generations","--out","/output","--workers",str(args.workers)]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda i:subprocess.run(command+["--worker",str(i)],check=True), range(args.workers)))


if __name__=="__main__":
    main()
