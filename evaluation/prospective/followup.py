"""Outcome-driven follow-up: test fixture-context availability with fresh matched controls."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import itertools
import json
import os
from pathlib import Path
import random
import sys

from generate import HERE, MODELS, digest, save, prompt, extract, ChatCompletions, InferenceError


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent",required=True,type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--freeze",action="store_true")
    args=p.parse_args()
    parent=args.parent.resolve()
    out=args.out.resolve()
    data=json.loads((HERE/"cases.json").read_text(encoding="utf-8"))
    schema=json.loads((parent/"calibration.json").read_text(encoding="utf-8"))["schemas"]["fastapi_items"]
    cases=[c for c in data["cases"] if c["service"]=="fastapi_items"]
    schedule=[]
    for c,model,arm,r in itertools.product(cases,MODELS,("fresh_basic","fixture_ids"),range(1,4)):
        text=prompt(c,"vague","basic",schema,data["base_url"])
        if arm=="fixture_ids":
            text+="\nFixture information: The service starts with existing item IDs foo, bar, and baz. There is no endpoint for listing or creating items."
        schedule.append({"id":f"{c['id']}-{arm}-{model.split('-')[-1]}-{r}","case_id":c["id"],
                         "wording":"vague","strategy":arm,"model":model,"repeat":r,"prompt":text,"prompt_sha256":digest(text.encode())})
    random.Random(34675).shuffle(schedule)
    frozen={"design":"post-hoc fixture context intervention; fresh independent controls","seed":34675,
            "parent_summary_sha256":digest((parent/"summary.json").read_bytes()),
            "settings":{"temperature":0,"reasoning_effort":"low","max_completion_tokens":3072},
            "protocol_sha256":digest((HERE/"followup-protocol.md").read_bytes()),
            "code_sha256":digest(Path(__file__).read_bytes()),"schedule":schedule}
    plan=out/"frozen-plan.json"
    if args.freeze:
        if plan.exists():raise SystemExit("Plan already frozen")
        save(plan,frozen)
        print("Frozen",len(schedule),"calls",flush=True)
        return
    if json.loads(plan.read_text(encoding="utf-8"))!=frozen:raise SystemExit("Frozen plan changed")
    os.environ["REQTEST_TOTAL_BUDGET_LEDGER"]=str(parent/"budget/project.json")
    os.environ["REQTEST_PROJECT_COST_LIMIT_USD"]="20"
    key=os.environ.get("GROQ_API_KEY")
    if not key:raise SystemExit("GROQ_API_KEY missing")
    for i,row in enumerate(schedule,1):
        target=out/"generations"/(row["id"]+".json")
        if target.exists():
            assert all(json.loads(target.read_text(encoding="utf-8"))[k]==v for k,v in row.items())
            continue
        os.environ["REQTEST_BUDGET_LEDGER"]=str(parent/"budget"/(row["model"].split("-")[-1]+".json"))
        client=ChatCompletions(row["model"],base_url="https://api.groq.com/openai/v1",api_key=key,
                               max_cost_usd=20,max_completion_tokens=3072)
        timestamp=datetime.now(timezone.utc).isoformat()
        try:
            raw,meta=client.generate(row["prompt"],temperature=0,reasoning_effort="low")
        except InferenceError as e:
            raise SystemExit(str(e).replace(key,"[redacted]")) from None
        raw=raw or ""
        save(target,{**row,"generation_status":"returned","raw":raw,"source":extract(raw),"metadata":meta,"timestamp_utc":timestamp})
        print(f"{i}/{len(schedule)} {row['id']}",flush=True)


if __name__=="__main__":
    main()
