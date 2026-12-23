"""Construct a fixed random legacy audit review packet, blind to classifier labels."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit_legacy_diagnostics import RUNS

RESULTS=ROOT/"results"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    audited=load(RESULTS/"legacy-diagnostic-audit.json")
    refs=[]
    kills=[]
    for study,(root,arms) in RUNS.items():
        for arm in arms:
            if arm in {"golden_tests","golden","selected-replay"}:
                continue
            folder=next((RESULTS/root/arm).rglob("execution_results.json")).parent
            entries=load(folder/"execution_results.json")["results"]
            manifest=load(folder/"generation_manifest.json")["tests"]
            display=arm or "adapted_prompt"
            for row in audited[study][display]["rows"]:
                rid=row["id"]
                candidates=[v for v in manifest if v["requirement_id"]==rid and v["mode"]=="valid"]
                source_path=folder/candidates[0]["test_file"] if candidates else None
                source=source_path.read_text(encoding="utf-8-sig") if source_path and source_path.is_file() else ""
                logs=[x for x in entries if x["requirement_id"]==rid and x["generation_mode"]=="valid"]
                ref=next((x for x in logs if x["execution_context"]=="valid"),{})
                identity={"study":study,"condition":display,"requirement_id":rid,"source_path":str(source_path.relative_to(ROOT)) if source_path else None}
                evidence={"source":source,"reference_returncode":ref.get("return_code"),"reference_output":ref.get("output","")}
                key={"reference_status":row["reference"]["status"],"strict_pass":row["reference"]["strict_pass"]}
                refs.append((identity,evidence,key))
                for m in row["official_kills"]:
                    mutation=next((v for v in logs if v.get("mutant_index_executed")==m and v["execution_context"]!="valid"),{})
                    marker=next((v for v in row["mutants"] if v["index"]==m),{})
                    kills.append(({**identity,"mutant":m},{**evidence,"mutant_returncode":mutation.get("return_code"),
                                   "mutant_output":mutation.get("output","")},{**key,"mutant_status":marker.get("status","unknown_execution"),
                                   "credit":m in row["assertion_kills"]}))
    assert len(refs)==330 and len(kills)==519
    rng=random.Random(47219)
    selected=[("reference",x) for x in rng.sample(refs,40)]+[("credited_mutant",x) for x in rng.sample(kills,40)]
    rng.shuffle(selected)
    packet, key=[],[]
    for index,(kind,(identity,evidence,prediction)) in enumerate(selected,1):
        tag=f"A{index:03d}"
        packet.append({"id":tag,"kind":kind,**evidence})
        key.append({"id":tag,**identity,**prediction})
    (out/"packet.json").write_text(json.dumps(packet,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"classifier-key.json").write_text(json.dumps(key,indent=2)+"\n",encoding="utf-8")
    with (out/"labels-template.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["id","reference_status","strict_pass","mutant_status","credit","notes"])
        writer.writerows([[item["id"],"","","","",""] for item in packet])
    (out/"sampling.json").write_text(json.dumps({"seed":47219,"population_reference":330,"population_credited_mutant":519,
        "sample_reference":40,"sample_credited_mutant":40,"packet_sha256":hashlib.sha256((out/"packet.json").read_bytes()).hexdigest()},indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
