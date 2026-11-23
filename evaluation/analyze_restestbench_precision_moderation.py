from __future__ import annotations
import argparse, csv, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from evaluation.summarize_restestbench_expanded import load_arm


def percentile(xs, p):
    xs=sorted(xs); x=(len(xs)-1)*p; lo=int(x); hi=min(lo+1,len(xs)-1)
    return xs[lo]*(hi-x)+xs[hi]*(x-lo)


def bootstrap_mean(rows, key, seed, n_boot=10_000):
    vals=[float(r[key]) for r in rows]; rng=random.Random(seed); n=len(vals)
    means=[sum(vals[rng.randrange(n)] for _ in range(n))/n for _ in range(n_boot)]
    return [percentile(means,.025),percentile(means,.975)]


def analyze(base:Path, sample_path:Path, out_path:Path):
    sample=json.loads(sample_path.read_text(encoding='utf-8'))
    protocol_path=ROOT/'evaluation'/'RESTESTBENCH_FASTAPI_PRECISION_MODERATION_PROTOCOL.md'
    ids=[int(r['id']) for r in sample['requirements']]
    cells={}
    for wording in ('precise','vague'):
        for strategy in ('reqtest_contract20','reqtest_traceable20'):
            arm=load_arm(base/wording,strategy,'fastapi')
            missing=set(ids)-set(arm['cases'])
            if missing: raise ValueError(f'{wording}/{strategy} missing requirement IDs: {sorted(missing)}')
            cells[(wording,strategy)]=arm
    per=[]
    for rid in ids:
        entry={'requirement_id':rid,'mutants_listed':cells[('precise','reqtest_contract20')]['cases'][rid]['mutants_listed']}
        rates={}
        for wording in ('precise','vague'):
            for strategy in ('reqtest_contract20','reqtest_traceable20'):
                case=cells[(wording,strategy)]['cases'][rid]
                den=case['mutants_listed']
                rate=case['mutants_killed']/den if den else 0.0
                rates[(wording,strategy)]=rate
                entry[f'{wording}_{strategy}']={'valid_pass':case['valid_pass'],'mutants_killed':case['mutants_killed'],'mutants_attempted':case['mutants_attempted'],'mutants_listed':den,'kill_rate_over_listed':rate}
        p=rates[('precise','reqtest_contract20')]-rates[('precise','reqtest_traceable20')]
        v=rates[('vague','reqtest_contract20')]-rates[('vague','reqtest_traceable20')]
        entry['contract_minus_traceable_precise']=p
        entry['contract_minus_traceable_vague']=v
        entry['precision_interaction_vague_minus_precise']=v-p
        per.append(entry)
    effects={}
    for name,key in [('precise','contract_minus_traceable_precise'),('vague','contract_minus_traceable_vague'),('interaction_vague_minus_precise','precision_interaction_vague_minus_precise')]:
        diffs=[r[key] for r in per]
        effects[name]={'equal_requirement_mean':sum(diffs)/len(diffs),'bootstrap_95_percentile_ci':bootstrap_mean(per,key,20261011),'requirements':len(diffs)}
    summary={}
    for (wording,strategy),arm in cells.items():
        summary[f'{wording}_{strategy}']={k:arm[k] for k in ('valid_passes','requirements','mutants_listed','mutants_attempted','mutants_killed','generation_cost_usd')}
    result={'study':'RESTestBench FastAPI precision moderation; post-hoc exploratory factorial comparison','frozen_protocol_sha256':sample.get('existing_protocol_sha256'),'protocol_file_sha256_after_execution_audit':__import__('hashlib').sha256(protocol_path.read_bytes()).hexdigest(),'sample_manifest_sha256':__import__('hashlib').sha256(sample_path.read_bytes()).hexdigest(),'requirement_ids':ids,'arms':summary,'primary_estimand':'(contract - traceable) vague minus (contract - traceable) precise; equal requirement weighting','effects':effects,'criterion':'Positive-direction support for moderation only if the interaction 95% bootstrap interval is wholly above zero; no general superiority inference.','execution_integrity_note':'A concurrent benchmark service reset briefly overlapped the traceable vague arm. Requirement 30 was rerun in isolation; its five mutant classifications in the evaluator output were replaced with the clean replay outcomes. Other requirement scores are retained from the completed original evaluator output. The saved traceable execution_results.json contains only the isolated requirement-30 replay, so mutants_attempted is derived from evaluator kill/survival classifications.','limitations':['Post-hoc extension after precise outcomes were observed.','One FastAPI service and one generation per requirement-condition-method cell.','Different wording cells can have different prompt difficulty; results do not establish performance on other services.','One vague traceable case (requirement 30) is replaced from a clean isolated replay after a concurrent-runner service reset overlap.'],'per_requirement':per}
    out_path.parent.mkdir(parents=True,exist_ok=True); out_path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    csv_path=out_path.with_suffix('.csv')
    with csv_path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['requirement_id','mutants_listed','precise_contract_kill_rate','precise_traceable_kill_rate','vague_contract_kill_rate','vague_traceable_kill_rate','contract_minus_traceable_precise','contract_minus_traceable_vague','precision_interaction_vague_minus_precise'])
        w.writeheader()
        for r in per:
            w.writerow({'requirement_id':r['requirement_id'],'mutants_listed':r['mutants_listed'],'precise_contract_kill_rate':r['precise_reqtest_contract20']['kill_rate_over_listed'],'precise_traceable_kill_rate':r['precise_reqtest_traceable20']['kill_rate_over_listed'],'vague_contract_kill_rate':r['vague_reqtest_contract20']['kill_rate_over_listed'],'vague_traceable_kill_rate':r['vague_reqtest_traceable20']['kill_rate_over_listed'],'contract_minus_traceable_precise':r['contract_minus_traceable_precise'],'contract_minus_traceable_vague':r['contract_minus_traceable_vague'],'precision_interaction_vague_minus_precise':r['precision_interaction_vague_minus_precise']})
    return result


def main():
    p=argparse.ArgumentParser(); p.add_argument('--results-dir',type=Path,default=ROOT/'results/restestbench-fastapi-precision-moderation-40'); p.add_argument('--sample',type=Path,default=ROOT/'results/restestbench-fastapi-precision-sample-40.json'); p.add_argument('--out',type=Path,default=ROOT/'results/restestbench-fastapi-precision-moderation-40/analysis.json'); a=p.parse_args(); r=analyze(a.results_dir,a.sample,a.out); print(json.dumps({'out':str(a.out),'effects':r['effects'],'arms':r['arms']},indent=2))

if __name__=='__main__': main()
