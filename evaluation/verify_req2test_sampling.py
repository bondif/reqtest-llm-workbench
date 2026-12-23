"""Reproduce the archived paired Req2Test holdout IDs from the exact parquet file."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from reqtest.data import partition_for_benchmark

p=argparse.ArgumentParser()
p.add_argument("--dataset",type=Path,required=True)
p.add_argument("--out",type=Path,required=True)
args=p.parse_args()
digest=hashlib.sha256()
with args.dataset.open("rb") as f:
    for chunk in iter(lambda:f.read(1024*1024),b""):
        digest.update(chunk)
expected="62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81"
assert digest.hexdigest()==expected
result={"dataset_sha256":expected,"seed":29,"test_fraction":0.2,"holdout_limit":200,"retrieval_corpus_size":2000,"languages":{}}
for lang in ("java","php"):
    held,corpus,stats=partition_for_benchmark(args.dataset,29,0.2,200,lang,2000)
    ids=[str(r["id"]) for r in held]
    matches={}
    for suffix in ("","-20b"):
        for arm in ("traceable","rag"):
            path=ROOT/"results"/f"req2test-expanded-200-{lang}{suffix}"/(arm+".jsonl")
            data=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            saved=[str(r["id"]) for r in data]
            matches[(suffix or "-120b")+"_"+arm]={"same_set":set(ids)==set(saved),"same_order":ids==saved}
            assert set(ids)==set(saved)
    result["languages"][lang]={"sample_ids":ids,"retrieval_ids":[str(r["id"]) for r in corpus],"partition":stats,"archived_matches":matches}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print("Verified original parquet SHA-256 and archived 200 IDs for both languages, models and strategies.")
