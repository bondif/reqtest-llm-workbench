#!/usr/bin/env python3
"""Preflight the maximum Groq cost reservation for a Qwen RAITG sensitivity run."""
from __future__ import annotations
import json, os, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
RAITG=ROOT/'data/cache/TestCaseGen_Research'
sys.path.insert(0,str(RAITG/'scripts'))
from reqtest.restestbench import ReqTestTool
from reqtest.llm import GROQ_MODEL_PRICING
import prompts
MODEL='qwen/qwen3.8-27b'
MAX_TOKENS=int(os.environ.get('RAITG_MAX_COMPLETION_TOKENS','2048'))
APPS={'httpbin','flaskr'}
FAKE='import pytest\ndef test_generated_behavior():\n    assert True\n'

def main():
    records=json.loads((RAITG/'datasets/combined.json').read_text(encoding='utf-8'))
    rows=[r for r in records if r['target_app'] in APPS]
    if len(rows)!=92: raise SystemExit(f'Unexpected selected case count: {len(rows)}')
    os.environ['REQTEST_STRATEGY']='traceable'; os.environ['REQTEST_MODEL']=MODEL
    tool=ReqTestTool()
    class CapturingClient:
        spent_usd=0.0
        def generate(self,prompt,**kwargs):
            prompts_seen.append(prompt); return FAKE,{}
    prompts_seen=[]
    tool.client=CapturingClient()
    with tempfile.TemporaryDirectory(prefix='reqtest-qwen-preflight-') as temp:
        d=Path(temp); spec=d/'empty-openapi.json'; spec.write_text('{}',encoding='utf-8')
        for i,row in enumerate(rows):
            tool.generate_test(row['statement'],str(d/f'{i}.py'),str(d),str(spec),'','http://127.0.0.1:8000')
    reqtest_initial=prompts_seen
    raitg_initial=[prompts.compose_prompt(r,target_framework='pytest',mode='full',inject_source=False) for r in rows]
    raitg_repairs=[prompts.repair_prompt(r,'💣'*8000,['synthetic verifier violation']*20) for r in rows]
    # The test-generator repair preserves the complete original prompt, the prior response,
    # and linter findings. Bound the prior response by 3,072 tokens at 4 bytes/token.
    reqtest_repairs=[p+'\n\nRevise the test source to fix these static findings. Return the complete corrected source.\n'
                     +'💣'*MAX_TOKENS+'\n'+'synthetic finding\n'*100 for p in reqtest_initial]
    input_bytes=(sum(len(x.encode('utf-8')) for x in reqtest_initial+raitg_initial+
                     reqtest_repairs+raitg_repairs))
    max_calls=2*len(rows)*2
    in_rate,out_rate=GROQ_MODEL_PRICING[MODEL]
    input_reserve=input_bytes*in_rate/1_000_000
    output_reserve=max_calls*MAX_TOKENS*out_rate/1_000_000
    total=input_reserve+output_reserve
    ledger=json.loads((ROOT/'results/groq-budget-ledger-qwen38.json').read_text(encoding='utf-8'))
    project=json.loads((ROOT/'results/groq-budget-total.json').read_text(encoding='utf-8'))
    pending=project.get('pending_reservations',[])
    project_pending=sum(float(x.get('reserved_usd',0.0)) for x in pending)
    project_headroom=20.0-float(project['total_cost_usd'])-project_pending
    model_pending=sum(float(x.get('reserved_usd',0.0)) for x in pending if x.get('model')==MODEL)
    cost_path=ROOT/'results/raitg-qwen38-sensitivity/generation-cost.json'
    if cost_path.exists():
        prior_cost=json.loads(cost_path.read_text(encoding='utf-8'))
        model_cap=float(prior_cost['extension_start_model_usd'])+float(prior_cost['model_extension_cap_usd'])
    else:
        model_cap=float(ledger['total_cost_usd'])+7.9
    model_headroom=model_cap-float(ledger['total_cost_usd'])-model_pending
    safe_headroom=min(project_headroom,model_headroom)
    result={'status':'PASS' if total<safe_headroom else 'FAIL','provider':'Groq','model':MODEL,
            'generated_arms':['reqtest_traceable','raitg_gptoss_reqonly'],'requirements':len(rows),
            'service_counts':{'httpbin':sum(r['target_app']=='httpbin' for r in rows),'flaskr':sum(r['target_app']=='flaskr' for r in rows)},
            'max_completion_tokens_per_request':MAX_TOKENS,'max_inference_calls_including_one_repair_per_case':max_calls,
            'input_prompt_bytes_upper_bound':input_bytes,'input_reservation_usd':round(input_reserve,8),
            'completion_reservation_usd':round(output_reserve,8),'maximum_total_request_reservation_usd':round(total,8),
            'current_project_spend_usd':project['total_cost_usd'],'project_hard_cap_usd':20.0,
            'project_pending_reservations_usd':round(project_pending,8),
            'project_headroom_usd':round(project_headroom,8),'current_model_spend_usd':ledger['total_cost_usd'],
            'model_extension_cap_usd':7.9,'planned_model_total_cap_usd':round(float(ledger['total_cost_usd'])+7.9,8),
            'model_pending_reservations_usd':round(model_pending,8),
            'model_remaining_extension_headroom_usd':round(model_headroom,8),
            'safe_headroom_usd':round(safe_headroom,8),
            'reasoning':'Qwen 3.8 API default is non-reasoning/instruct mode; no chain-of-thought prompt or training.',
            'limitations':['This is a maximum-reservation estimate, not observed inference cost.',
                'The dataset and earlier ReqTest results are known; this is a post-hoc cross-model sensitivity study, not a fresh holdout.',
                'Static verifier repair prompt sizes are conservatively bounded; the actual shared hard-budget guard still decides each request before transport.']}
    out=ROOT/'results/raitg-qwen38-sensitivity/preflight.json'
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    if result['status']!='PASS': raise SystemExit('Preflight exceeds project headroom; no inference should be run.')
if __name__=='__main__': main()
