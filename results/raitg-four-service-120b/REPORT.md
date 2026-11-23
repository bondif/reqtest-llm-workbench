# Four-service RAITG comparison with GPT-OSS 120B

## Design

This post-hoc model-sensitivity replication uses all 172 requirements and 293 frozen mutants from the public RAITG v5 corpus: httpbin (49/161), FastAPI-restful (40/46), Flaskr (43/32), and FastAPI Task Manager (40/54). ReqTest traceable and the official RAITG requirement-only and source-grounded prompts were generated with Groq `openai/gpt-oss-120b` at temperature zero. RAITG's already-published Claude artifacts were also evaluated in the same harness as cross-model context. Each generated test had to pass alone on its original service; invalid tests score zero and are not run against mutants.

The primary outcome is the equally weighted mean, across services, of the per-requirement fraction of all service mutants killed by that requirement's test. The percentile intervals resample requirements within service (10,000 replicates, seed 20261011). They quantify within-corpus requirement variation, not variation across projects or model seeds. The protocol was frozen before 120B inference, but the corpus and earlier 20B results were already known.

## Results

| Arm | Equal-service requirement-mutant score | Valid on original service |
|---|---:|---:|
| ReqTest traceable, GPT-OSS 120B | 1.48% | 37.71% |
| RAITG requirement-only, GPT-OSS 120B | 0.00% | 0.00% |
| RAITG source-grounded, GPT-OSS 120B | 0.02% | 0.51% |
| RAITG published requirement-only artifacts | 2.11% | 30.17% |
| RAITG published source-grounded artifacts | 3.91% | 42.29% |

ReqTest minus same-model RAITG was +1.48 percentage points (95% CI +0.99 to +1.99) against requirement-only and +1.47 points (+0.98 to +1.98) against source-grounded. Validity differences were +37.71 points (+30.56 to +44.92) and +37.20 points (+30.13 to +44.38), respectively. These contrasts are dominated by low validity in the exact same-model RAITG generations: neither RAITG arm passed an original-service test on three services, and the source-grounded arm passed only 1/49 on httpbin.

ReqTest did not outperform the published artifacts. Against published source-grounded, the primary difference was −2.43 points (95% CI −3.38 to −1.52), with validity −4.58 points (−13.34 to +4.20). Against published requirement-only, score was −0.63 points (−1.45 to +0.15) while validity was +7.54 points (−1.19 to +16.31). The primary score favors published source-grounded in all but one service; Task Manager accounts for a particularly large gap (ReqTest 21/40 valid and 21/54 mutants killed; published full 30/40 and 38/54).

| Service | ReqTest traceable | Same-model RAITG full | Published RAITG full |
|---|---:|---:|---:|
| httpbin | 15/49 valid; 37/161 mutants killed | 1/49; 5/161 | 26/49; 52/161 |
| FastAPI-restful | 15/40; 8/46 | 0/40; 1/46 | 9/40; 11/46 |
| Flaskr | 13/43; 10/32 | 0/43; 4/32 | 8/43; 19/32 |
| FastAPI Task Manager | 21/40; 21/54 | 0/40; 1/54 | 30/40; 38/54 |

Raw mutant totals can include process-level kills not attributable to a named valid requirement test. The primary score only credits mutant kills assigned to a requirement's test; consult `per-requirement-metrics.csv` and the per-app mutant CSVs for attribution.

## Interpretation and limits

This replication preserves a configuration-specific advantage over the same-model RAITG prompt pipeline, but does not reproduce that advantage against RAITG's published artifacts. It therefore does not establish that ReqTest is superior to RAITG as a system. The 20B and 120B replications differ in magnitude and service-level outcomes, demonstrating model sensitivity rather than a stable cross-model claim. One generation per requirement, four applications from one benchmark release, post-hoc corpus reuse, no seed replication, and no blinded human assessment limit inference. The research contribution remains a candidate reproducible software workflow; these results cannot prove global originality.

## Reproduction and artifacts

The frozen design is in [`RAITG_120B_FOUR_SERVICE_PROTOCOL.md`](../../evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md). Generation, scoring, analysis, hashes, raw suites, mutation results, and cost audit are retained in this directory. Scoring and analysis make no model calls.

Recorded inference cost was $1.13318535 for this extension, bringing the shared project ledger to $5.9404542 of the user-set $20 ceiling after subsequent judge inference. The hard project limit was not approached.

## Auxiliary blinded automated-judge assessment

To complement (not replace) the pending human review, one blinded Groq GPT-OSS 20B judge rated the same 160 anonymous artifacts: 80 paired requirements across the four services. All ratings completed. The frozen human packet's condition labels were not sent to the judge. The judge used the same four 1–5 rubric dimensions, including the frozen protocol's unsupported-claims direction (1 = no material unsupported behavior; 5 = several important unsupported behaviors); no reasoning traces were requested or retained. An earlier run with a reversed secondary rubric scale is preserved under `human-review/auto-judge-initial-rubric-superseded/` for audit and is excluded from the reported analysis. This is an exploratory single-judge pass, and its opinions are not independent human evidence.

For primary perceived test correctness, ReqTest minus published RAITG was −0.45 points on the 1–5 scale (service-stratified 95% percentile bootstrap CI −0.725 to −0.1875; paired requirement win/tie/loss 8/45/27). Service-level differences were −0.35 for httpbin, 0.00 for FastAPI-restful, −0.90 for Flaskr, and −0.55 for FastAPI Task Manager. This favors the published artifacts on the judge's perceived-correctness rubric and does not support ReqTest superiority. It does not supersede the execution-based mutation results above; the two outcomes measure different things.

Raw responses, token usage, costs, anonymous ratings, and the service-stratified analysis are in [`human-review/auto-judge/`](human-review/auto-judge/). The runner is [`evaluation/run_raitg_groq_judge.py`](../../evaluation/run_raitg_groq_judge.py), and analysis is [`evaluation/analyze_raitg_auto_judge.py`](../../evaluation/analyze_raitg_auto_judge.py). Across the judge runs and one-item diagnostic, the recorded additional 20B inference spend was $0.166699875; shared recorded Groq spend is now $5.7397518/$20. Human ratings remain uncollected.

### Alignment with execution evidence

As a separate exploratory check, we joined all 160 automated correctness ratings with the matching 120B ReqTest or published-RAITG per-requirement execution outcomes. After centering ranks within service and artifact condition, correctness-rating association was weak for original-service validity (adjusted rank correlation 0.030; requirement-clustered 95% CI −0.131 to 0.192) and for requirement-mutant score (0.060; 95% CI −0.075 to 0.192). Both intervals include zero. In the pooled, unadjusted observations, the corresponding correlations were 0.123 and 0.172; the attenuation after service/condition adjustment shows why pooled agreement can be confounded. Mean judge correctness was 4.625 for artifacts passing the original service (n=64) and 4.521 for failing artifacts (n=96); it was 4.818 when at least one named mutant was killed (n=44) versus 4.466 with no attributed kill (n=116). The five-point judge scale is ceiling-compressed, and mutation scores contain many zeros. These results are not a validity study of an LLM judge and do not establish requirements correctness; they indicate the automated scores and execution indicators should be reported separately. The analysis is reproducible with [`evaluation/analyze_raitg_evidence_alignment.py`](../../evaluation/analyze_raitg_evidence_alignment.py); the plan for future independent ratings is [`evaluation/RAITG_HUMAN_REVIEW_PROTOCOL_AMENDMENT_1.md`](../../evaluation/RAITG_HUMAN_REVIEW_PROTOCOL_AMENDMENT_1.md).


### Second automated judge and cross-judge agreement

A second blinded pass used Groq `qwen/qwen3.8-27b` with reasoning disabled on the same 160 anonymous artifacts. ReqTest minus published RAITG correctness was −0.6875/5 (service-stratified 95% percentile bootstrap CI −0.9625 to −0.4125; paired requirement win/tie/loss 12/29/39), again favoring the published artifacts. The two automated judges' correctness ratings had linearly weighted Cohen's κ = 0.370, 48.1% exact agreement, and 87.5% within-one-point agreement. This is between-model agreement, not human inter-rater reliability. For Qwen ratings, service-and-condition-adjusted rank associations with original-service validity and mutation score were 0.039 (95% CI −0.131 to 0.212) and 0.013 (−0.137 to 0.168); both intervals include zero. The Qwen pass cost $0.2007024; shared project spend is $5.9404542/$20. Qwen 3.8 27B is a Groq preview model, so these judgments are exploratory and model-version sensitive. See `human-review/auto-judge-qwen38/` and `human-review/cross-judge-analysis.json`.
