"""Test every recovered T4 node with the additional payload variant, separately."""
import argparse
from pathlib import Path
import subprocess
from isolated_nodes import HERE, load, sha, capture, passed, detected


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--image",default="reqtest-prospective:local")
    p.add_argument("--worker",action="store_true")
    a=p.parse_args()
    if not a.worker:
        root=HERE.parents[1]
        a.out.mkdir(parents=True,exist_ok=True)
        if any(a.out.iterdir()):
            raise SystemExit("Choose a fresh output folder.")
        subprocess.run(["docker","run","--rm","--network","none","--cap-drop","ALL",
                        "--security-opt","no-new-privileges","--read-only","--tmpfs","/tmp:rw,size=128m",
                        "--pids-limit","128","--memory","1g","--user","65534:65534","-e","PYTHONPATH=/pkg",
                        "-v",str(root/"reqtest")+":/pkg/reqtest:ro","-v",str(HERE)+":/experiment:ro",
                        "-v",str(root/"results/scoring-sensitivity/isolated")+":/isolated:ro",
                        "-v",str(root/"results/prospective-diagnostic/generations")+":/generations:ro",
                        "-v",str(root/"results/extensions/message-probe/calibration.json")+":/variant.json:ro",
                        "-v",str(a.out.resolve())+":/output",a.image,"python","/experiment/recovered_message.py",
                        "--worker","--out","/output"],check=True)
        return
    import runner
    case=next(c for c in runner.CASES["cases"] if c["id"]=="T4")
    variant=load(Path("/variant.json"))["variant"]
    for f in sorted(Path("/isolated").glob("*.json")):
        r=load(f)
        if r["case_id"]!="T4":
            continue
        source=load(Path("/generations")/(r["suite"]+".json"))["source"]
        assert r["source_sha256"]==sha(source)
        ref=capture(case,r["node"],source,None)
        assert passed(ref)
        mut=capture(case,r["node"],source,variant)
        outcome="detected" if detected(mut) else "survived" if passed(mut) else "other"
        runner.atomic_json(a.out/f.name,dict(suite=r["suite"],node=r["node"],source_sha256=sha(source),
                                            variant=variant,reference=ref,mutant=mut,outcome=outcome))
        print(r["suite"],outcome,flush=True)


if __name__=="__main__":
    main()
