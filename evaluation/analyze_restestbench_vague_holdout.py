from __future__ import annotations
import hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/restestbench-fastapi-vague-holdout-22'
SEED = 20261012
B = 10_000
IDS = [r['id'] for r in json.loads((OUT/'freeze.json').read_text())['requirements']]
ARM_PATHS = {'traceable':'traceable','contract':'contract','apitestgenie_prompt':'apitestgenie-prompt','portfolio':'selected-replay','golden':'golden'}

def read_arm(label):
    path = OUT / ARM_PATHS[label] / 'fastapi/evaluation_results.json'
    doc = json.loads(path.read_text(encoding='utf-8'))
    return {str(r['requirement_id']): r['valid_test'] for r in doc['requirements']}, doc

def rate_map(valids, counts):
    result = {}
    for rid in map(str, IDS):
        row = valids[rid]
        kills = len(set(row.get('mutants_killed', []))) if row.get('passes_on_valid') else 0
        result[rid] = {'passes_reference': bool(row.get('passes_on_valid')),
                       'mutants_killed': kills, 'mutant_count': counts[rid],
                       'kill_fraction': kills/counts[rid] if counts[rid] else 0.0}
    return result

def bootstrap_diff(a, b, seed):
    diffs = [a[str(i)]['kill_fraction'] - b[str(i)]['kill_fraction'] for i in IDS]
    rng = random.Random(seed)
    means = [sum(diffs[rng.randrange(len(diffs))] for _ in diffs)/len(diffs) for _ in range(B)]
    ordered = sorted(means)
    return {'mean_difference':sum(diffs)/len(diffs),
            'ci95_percentile':[ordered[int(.025*(B-1))], ordered[int(.975*(B-1))]],
            'probability_difference_gt_zero':sum(x>0 for x in means)/B,
            'paired_case_differences':dict(zip(map(str,IDS),diffs)),
            'bootstrap_resamples':B,'seed':seed}

freeze=json.loads((OUT/'freeze.json').read_text())
counts={str(r['id']):r['mutant_count'] for r in freeze['requirements']}
arm_valids={}; raw={}; metrics={}
for label in ARM_PATHS:
    arm_valids[label], raw[label] = read_arm(label)
    metrics[label] = rate_map(arm_valids[label], counts)
    passes=sum(x['passes_reference'] for x in metrics[label].values())
    kills=sum(x['mutants_killed'] for x in metrics[label].values())
    m=sum(counts.values())
    pass_mutants=sum(counts[k] for k,x in metrics[label].items() if x['passes_reference'])
    metrics[label+'_summary']={'reference_passes':passes,'reference_pass_rate':passes/len(IDS),
        'mutants_killed':kills,'mutants_total':m,'pooled_kill_fraction':kills/m,
        'requirement_equal_weighted_kill_fraction':sum(x['kill_fraction'] for x in metrics[label].values())/len(IDS),
        'conditional_kill_fraction_on_reference_passing_cases':
            (sum(x['mutants_killed'] for x in metrics[label].values())/pass_mutants if pass_mutants else None),
        'mutant_slots_skipped_after_reference_failure':m-pass_mutants}

selection=json.loads((OUT/'selected-portfolio/selection.json').read_text())
priority_map=dict(zip(selection['candidate_priority_order'], ['traceable','contract','apitestgenie_prompt']))
choice_counts={}
source_hash_checks=[]
lineage_outcome_checks=[]
for row in selection['tests']:
    rid=str(row['requirement_id']); choice=row['selection']; choice_counts[choice]=choice_counts.get(choice,0)+1
    if row['selected_valid_pass']:
        src=OUT/'selected-portfolio'/row['test_file']
        replay=OUT/'selected-replay/fastapi/generated_tests'/f'req_{rid}'/'test_api.py'
        source_hash_checks.append({'requirement_id':int(rid),'hash_matches':
            hashlib.sha256(src.read_bytes()).hexdigest()==row['source_sha256']==hashlib.sha256(replay.read_bytes()).hexdigest()})
        source_arm=priority_map[choice]
        chosen=metrics[source_arm][rid]; actual=metrics['portfolio'][rid]
        lineage_outcome_checks.append({'requirement_id':int(rid),'source_arm':source_arm,
            'pass_matches':chosen['passes_reference']==actual['passes_reference'],
            'kill_count_matches':chosen['mutants_killed']==actual['mutants_killed']})
    else:
        source_hash_checks.append({'requirement_id':int(rid),'hash_matches':None})
        actual=metrics['portfolio'][rid]
        lineage_outcome_checks.append({'requirement_id':int(rid),'source_arm':None,
            'pass_matches':not actual['passes_reference'],'kill_count_matches':actual['mutants_killed']==0})

comparisons={}
for ix, baseline in enumerate(['traceable','contract','apitestgenie_prompt']):
    comparisons['portfolio_minus_'+baseline]=bootstrap_diff(metrics['portfolio'],metrics[baseline],SEED+ix)

costs={}
for label,path in [('traceable','traceable'),('contract','contract'),('apitestgenie_prompt','apitestgenie-prompt')]:
    manifest=json.loads((OUT/path/'fastapi/generation_manifest.json').read_text())
    vals=[float(r.get('generation_cost') or 0) for r in manifest.get('tests',[])]
    times=[float(r.get('generation_time_seconds') or 0) for r in manifest.get('tests',[])]
    costs[label]={'cases':len(vals),'inference_cost_usd':sum(vals),'generation_time_seconds_sum':sum(times)}

analysis={'evaluation':'exploratory; new wording condition but requirement intents overlap prior precise runs',
          'benchmark_commit':freeze['benchmark_commit'],'case_ids':IDS,'case_count':len(IDS),
          'total_mutants':sum(counts.values()),'primary_metric':'requirement-equal-weighted mutant-kill fraction; reference-invalid suites score zero',
          'arm_summaries':{k:v for k,v in metrics.items() if k.endswith('_summary')},
          'per_requirement':{label:metrics[label] for label in ARM_PATHS},
          'selection_counts':selection['selection_counts'],'selection_priority':priority_map,
          'selection_uses_mutant_results':selection['selection_uses_mutant_results'],
          'selection_source_hashes_all_match':all(x['hash_matches'] is True for x in source_hash_checks if x['hash_matches'] is not None),
          'selected_replay_outcomes_match_selected_sources':all(x['pass_matches'] and x['kill_count_matches'] for x in lineage_outcome_checks),
          'selection_hash_checks':source_hash_checks,'selection_outcome_lineage_checks':lineage_outcome_checks,
          'paired_requirement_bootstrap_comparisons':comparisons,
          'costs':costs,'bootstrap_resamples':B,'bootstrap_seed':SEED,
          'caveats':['One service, one model, one generation per candidate and 22 cases.',
            'The 22 natural-language variants are new to the vague condition; the same requirement intents appeared previously in precise form.',
            'The selected suite uses reference pass/fail as its gate and mutation outcomes are held back from selection.',
            'The APITestGenie comparator reuses public prompts adapted to pytest and is not its full RAG system.',
            'The 47 mutants are benchmark-defined and do not establish real-world defect coverage.']}
(OUT/'analysis.json').write_text(json.dumps(analysis,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'summaries':analysis['arm_summaries'],'selection_counts':analysis['selection_counts'],'costs':costs,'comparisons':{k:{'mean_difference':v['mean_difference'],'ci95':v['ci95_percentile'],'p_gt0':v['probability_difference_gt_zero']} for k,v in comparisons.items()},'source_hashes_match':analysis['selection_source_hashes_all_match'],'source_outcomes_match':analysis['selected_replay_outcomes_match_selected_sources']},indent=2))
