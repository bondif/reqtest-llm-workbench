# Exploratory 22-case vague-wording holdout

Status: completed; exploratory evaluation, not a superiority or novelty demonstration.

## Frozen question and sample

We tested whether ordered selection of an executable candidate improves RESTestBench outcomes when vague requirement wording is used. The sample is exactly the 22 FastAPI requirement IDs never seen in a saved `use_precise=false` run before the first new generation. The coverage audit identified 7 prior vague-run configs covering the other 41 IDs. All 22 underlying requirement intents had previously appeared in precise form, so this is a **wording-condition generalization holdout**, not an intent-level independent test set. The freeze manifest SHA-256 is `d5fdd18d9c7f19ea83034c141f060b1d64f7b3516f938fc302a4daede2b7a8a4`.

The benchmark is RESTestBench commit `4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae`, with 22 requirements and 47 listed mutants. The documented WSL host-run service lifecycle retained RESTestBench's requirement data, mutations, executor, and evaluator; it does not test Docker setup. All five completed arms passed `integrations/restestbench/check_run.py`.

## Conditions and selection

Three candidate generators ran once each on each vague requirement using Groq GPT-OSS 20B at temperature 0: ReqTest traceable, ReqTest contract, and an APITestGenie public-prompt adaptation to Python/pytest. This adaptation is not the complete APITestGenie RAG system. There was no training, RAG, or chain-of-thought. A fixed ordered selector used only whether each suite passed the unmutated reference: traceable → contract → adapted prompt. It selected 15 traceable suites, 2 contract suites, 0 adapted-prompt suites, and a zero-score placeholder for 5 requirements for which no candidate passed. It did not inspect mutant outcomes. The selected files were replayed through the official benchmark path; chosen-source hashes and all replayed reference/mutant outcomes matched the selected candidates.

## Results

Primary outcome: mean per-requirement mutant-kill fraction, with reference-invalid suites scoring zero. Pooled kills are also shown because mutant counts differ by requirement.

| Condition | Reference pass | Pooled mutant kills | Requirement-equal-weighted kill fraction | Conditional kill fraction among reference-passing cases |
|---|---:|---:|---:|---:|
| ReqTest traceable | 15/22 (68.2%) | 26/47 (55.3%) | 61.4% | 26/29 (89.7%) |
| ReqTest contract | 15/22 (68.2%) | 23/47 (48.9%) | 53.0% | 23/31 (74.2%) |
| APITestGenie-prompt adaptation | 15/22 (68.2%) | 25/47 (53.2%) | 59.1% | 25/30 (83.3%) |
| Reference-gated portfolio | 17/22 (77.3%) | 28/47 (59.6%) | 64.4% | 28/34 (82.4%) |
| RESTestBench golden tests | 22/22 (100%) | 47/47 (100%) | 100% | 47/47 (100%) |

Paired bootstrap differences for the primary outcome (10,000 requirement resamples, seed 20261012): portfolio minus traceable **+3.03 percentage points** (95% percentile interval **[0.00, +9.09]**); minus the APITestGenie-prompt adaptation **+5.30 points** (**[0.00, +11.36]**); minus contract **+11.36 points** (**[+3.03, +22.73]**). The interval against the stronger traceable arm includes zero, as does the interval against the prompt adaptation. The fixed selection rule improved reference-pass count by 2/22 in this sample, but the selected suites' conditional mutant kill fraction (82.4%) is below traceable's (89.7%). The score difference therefore does not show statistically reliable test-quality superiority. Golden tests exceed the portfolio by 35/47 pooled kills.

Inference charges were **$0.0242622** traceable, **$0.02523435** contract, and **$0.018567225** adapted prompt; total **$0.068063775** for 66 candidate cases. The shared project ledger moved from $11.173821825 to **$11.2418856 / $20**, with no pending reservations. No alert configuration was changed.

## Interpretation and next evaluation

This run verifies end-to-end candidate generation, first-valid selection, source provenance, and official replay on one service and one small wording slice. It offers a narrow operational result: reference-gated selection found two additional valid suites without consulting mutants. It does **not** prove method originality, reliable mutant-score improvement, global ReqTest superiority, or benefit on independent requirement intents. The better next test is a prospective, multi-service, intent-held-out comparison with several generations per method; selection priorities should be frozen before those outcomes.

## Artifacts and reproduction

- Frozen inputs and implementation digests: [`freeze.json`](freeze.json) and [`freeze.sha256`](freeze.sha256)
- Prior-condition coverage proof: [`coverage_audit.json`](coverage_audit.json)
- Machine-readable per-requirement outcomes and bootstrap intervals: [`analysis.json`](analysis.json)
- Analyzer: [`evaluation/analyze_restestbench_vague_holdout.py`](../../evaluation/analyze_restestbench_vague_holdout.py)
- Protocol: [`evaluation/RESTESTBENCH_FASTAPI_VAGUE_HOLDOUT_PROTOCOL.md`](../../evaluation/RESTESTBENCH_FASTAPI_VAGUE_HOLDOUT_PROTOCOL.md)
- Raw official outputs: `traceable/`, `contract/`, `apitestgenie-prompt/`, `selected-replay/`, and `golden/`

Recompute the analysis with:

```powershell
python evaluation/analyze_restestbench_vague_holdout.py
```

Recheck any run with:

```powershell
python integrations/restestbench/check_run.py results/restestbench-fastapi-vague-holdout-22/<arm> --service fastapi --phases generate execute evaluate
```
