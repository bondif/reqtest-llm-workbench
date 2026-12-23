# Prospective diagnostic results

## Design

Eight intents from pinned FastAPI and Flask-RESTX public tutorial services, two wordings, four matched prompts, two GPT-OSS models and three independent calls yield 384 planned suites. Eight author-written reference tests passed on the original implementations and detected all 16 seeded mutants by assertion. The frozen plan and protocols precede inference. The 48-call fixture intervention is a separately identified post-hoc experiment.

## Same-suite transitions

| Outcome | Count |
| --- | ---: |
| Returned and evaluated | 384 |
| Valid Python, test function and recognized assertion site | 383 |
| Strict reference pass and observed assertion site | 245 |
| At least one assertion mutant kill | 245 |
| Both listed mutants | 228 |
| One listed mutant | 17 |
| Syntax error before reference execution | 1 |
| Reference failures among 383 structurally admissible suites | 138 |
| Total suites excluded by the strict gate | 139 |

The strict effective score is **61.59%** (473/768 listed suite-mutant pairs), whereas counting all nonzero mutant process exits among accepted suites produces 62.11% (477/768). In the 490 actually executed mutant cases, 473 failed in a test-call assertion, 13 passed, and four errored during a fixture assertion. The four fixture errors receive no credit in the frozen primary definition. All strict reference passes had an observed assertion site and at least one kill. The extra gate and assertion trace do not improve the acceptance count over exit zero in this sample; they locate and qualify the evidence. The conditional mean among qualifying suites is 96.53%, suggesting the mutant pairs are relatively easy once the tests execute.

| Reference status | Count |
| --- | ---: |
| assertion_failure | 80 |
| collection_or_setup_error | 37 |
| reference_pass | 245 |
| syntax_error | 1 |
| test_failure_other | 20 |
| timeout | 1 |

## Balanced prompt results

| Strategy | Strict passes / planned | Full kills | Strict effective score |
| --- | ---: | ---: | ---: |
| basic | 63/96 | 58 | 63.02% |
| contract | 57/96 | 55 | 58.33% |
| published_prompt | 64/96 | 60 | 64.58% |
| traceable | 61/96 | 55 | 60.42% |

| Model | Wording | Strategy | Strict passes / planned | Score |
| --- | --- | --- | ---: | ---: |
| openai/gpt-oss-120b | precise | basic | 18/24 | 75.00% |
| openai/gpt-oss-120b | precise | contract | 20/24 | 83.33% |
| openai/gpt-oss-120b | precise | published_prompt | 23/24 | 93.75% |
| openai/gpt-oss-120b | precise | traceable | 21/24 | 83.33% |
| openai/gpt-oss-120b | vague | basic | 13/24 | 45.83% |
| openai/gpt-oss-120b | vague | contract | 8/24 | 31.25% |
| openai/gpt-oss-120b | vague | published_prompt | 13/24 | 50.00% |
| openai/gpt-oss-120b | vague | traceable | 8/24 | 31.25% |
| openai/gpt-oss-20b | precise | basic | 20/24 | 81.25% |
| openai/gpt-oss-20b | precise | contract | 20/24 | 83.33% |
| openai/gpt-oss-20b | precise | published_prompt | 21/24 | 87.50% |
| openai/gpt-oss-20b | precise | traceable | 22/24 | 91.67% |
| openai/gpt-oss-20b | vague | basic | 12/24 | 50.00% |
| openai/gpt-oss-20b | vague | contract | 9/24 | 35.42% |
| openai/gpt-oss-20b | vague | published_prompt | 7/24 | 27.08% |
| openai/gpt-oss-20b | vague | traceable | 10/24 | 35.42% |

| Contrast | Difference (percentage points) | 95% descriptive interval |
| --- | ---: | ---: |
| contract_minus_basic | -4.69 | [-11.46, +2.08] |
| published_prompt_minus_basic | +1.56 | [-9.90, +13.54] |
| traceable_minus_basic | -2.60 | [-11.98, +7.29] |
| contract_minus_traceable | -2.08 | [-6.77, +3.12] |
| precise_minus_vague | +46.61 | [+38.54, +54.69] |
| 120b_minus_20b | +0.26 | [-8.07, +11.72] |
| 120b_contract_minus_basic | -3.12 | [-13.54, +7.29] |
| 120b_published_prompt_minus_basic | +11.46 | [-3.13, +29.17] |
| 120b_traceable_minus_basic | -3.12 | [-13.54, +7.29] |
| 20b_contract_minus_basic | -6.25 | [-18.75, +2.08] |
| 20b_published_prompt_minus_basic | -8.33 | [-25.00, +8.33] |
| 20b_traceable_minus_basic | -2.08 | [-16.67, +9.37] |

Intervals resample the four intents within each of two fixed services while preserving the repeated calls and paired conditions. The model/wording results do not justify a general performance claim. There are 34 varying groups among 128 groups of three repetitions. Exact trace IDs appeared in 191/192 prompted suites. See summary.json for the full 32 service-specific cells.

## Diagnostic-driven fixture probe

An automated search of all reference failure logs identified 83 HTTP 500 patterns, all in less explicit FastAPI suites. The tutorial has fixed item identifiers and its schema lacks enumeration of valid IDs. A post-hoc comparison froze 48 fresh calls: basic versus basic plus the three existing IDs and absence of list/create endpoints. Results:

| Arm | Strict passes | Assertion kills / 48 | Score | HTTP 500 evidence |
| --- | ---: | ---: | ---: | ---: |
| fresh_basic | 4/24 | 7/48 | 14.58% | 20 |
| fixture_ids | 9/24 | 18/48 | 37.50% | 14 |

Fixture context minus fresh basic was +22.92 percentage points, descriptive interval [-8.33, +56.25]. The 120B score increased from 0.00% to 50.00%; the 20B score fell from 29.17% to 25.00%. The aggregate direction is promising but the sample and model sensitivity prevent a stable causal claim.

## Artifacts and limitations

The [frozen plan](frozen-plan.json), [full primary summary](summary.json), [per-suite scores](scores.csv), [reference log evidence](reference-log-patterns.json), [follow-up plan](followup/frozen-plan.json) and [follow-up summary](followup/summary.json) are recomputable from the per-call and per-execution files. The [review packet](review-packet.csv) is unscored. The source revisions, environments, and protocols accompany the [reproduction guide](../../evaluation/prospective/README.md). The sample is small, the fault set is author constructed, and meaningful assertion semantics and mutant relevance have not been independently adjudicated.

## Pilot planning

The completed eight-intent experiment may serve as a pilot for planning additional intents. A two-sided normal approximation with the observed within-service paired variances, 80% target power, 5% significance, a 10-point effect and equal allocation to the same two services gives illustrative totals of 32 intents for published prompt versus basic, 22 for traceable versus basic, and 12 for contract versus basic. The variance estimates are unstable with four intents per service. This calculation does not account for between-project heterogeneity and was not a prospective power calculation. See pilot-planning.json and evaluation/prospective/plan_sample.py.
