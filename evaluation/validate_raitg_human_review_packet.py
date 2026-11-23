#!/usr/bin/env python3
"""Validate that the blinded RAITG review packet is complete and separated from its key."""
from __future__ import annotations
import csv, hashlib, json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PACKET=ROOT/'results/raitg-four-service-120b/human-review/annotation.csv'
GUIDE=ROOT/'results/raitg-four-service-120b/human-review/reviewer-guide.md'
KEY=ROOT/'results/raitg-four-service-120b/human-review/private/unblinding-key.csv'
OUT=ROOT/'results/raitg-four-service-120b/human-review/packet-validation.json'

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    with PACKET.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f); rows=list(reader); fields=reader.fieldnames
    with KEY.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f); key=list(reader); key_fields=reader.fieldnames
    assert len(rows)==160, f'Expected 160 rating rows, got {len(rows)}'
    ids=[row['item_id'] for row in rows]
    assert len(ids)==len(set(ids)), 'item_id values must be unique'
    assert set(key_fields)=={'item_id','condition','original_id'}
    assert {row['item_id'] for row in key}==set(ids), 'private key must map every packet row exactly once'
    assert not ({'condition','original_id','model','provider'} & set(fields)), 'blinding metadata leaked into packet columns'
    assert all(not row['reviewer_id'] and not row['comments'] for row in rows), 'reviewer fields must start blank'
    rating_fields=['requirement_coverage_1_5','test_correctness_1_5','unsupported_claims_1_5','actionability_1_5']
    assert all(not row[name] for row in rows for name in rating_fields), 'rating fields must start blank'
    assert all(not row['reference_test'] for row in rows), 'unexpected reference test content in review packet'
    pair_counts=Counter(row['original_id'] for row in key)
    assert len(pair_counts)==80 and set(pair_counts.values())=={2}, 'expected two methods per each of 80 requirements'
    conditions=Counter(row['condition'] for row in key)
    assert len(conditions)==2 and all(n==80 for n in conditions.values()), 'expected 80 artifacts per method'
    req_by_item={row['item_id']:row['requirement'] for row in rows}
    assert all(len({req_by_item[k['item_id']] for k in key if k['original_id']==rid})==1 for rid in pair_counts), 'paired requirement text differs'
    guide=GUIDE.read_text(encoding='utf-8')
    protocol=(ROOT/'evaluation/RAITG_HUMAN_REVIEW_PROTOCOL.md').read_text(encoding='utf-8')
    assert 'Do not execute the test' in guide and 'names and the row-to-method mapping are withheld' in guide
    assert 'Two reviewers should independently score every item' in protocol and 'without discussing ratings' in protocol
    result={'status':'validated','packet_rows':len(rows),'unique_anonymous_ids':len(set(ids)),
            'requirement_clusters':len(pair_counts),'paired_artifacts_per_requirement':2,
            'number_of_method_conditions':len(conditions),'artifacts_per_condition':sorted(conditions.values()),'rating_fields_blank':True,
            'reviewer_fields_blank':True,'reference_test_column_empty':True,
            'unblinding_key_is_separate':True,'reviewer_guide_blinding_and_no_execution_policy':True,'protocol_requires_two_independent_reviewers':True,
            'packet_sha256':digest(PACKET),'reviewer_guide_sha256':digest(GUIDE),'private_key_sha256':digest(KEY),
            'limitations':['Code style may partly reveal method despite randomized anonymous IDs.',
                           'Artifacts and execution/mutation outcomes are known before rating; this review is exploratory.',
                           'Validation confirms packet integrity, not that any human reviews have occurred.']}
    OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='private_key_sha256'},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
