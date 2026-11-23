# ReqTest evaluation summary

This records exploratory results; it is not a paper and does not support a general superiority claim.

## Prior-art search update

A reproducible discovery search across OpenAlex, Crossref, and arXiv is recorded in [`PRIOR_ART_SEARCH_2026-10-12.md`](../evaluation/PRIOR_ART_SEARCH_2026-10-12.md), with query script and raw results. It verifies direct 2026 tool overlap: APITestGenie generates and executes API tests from business requirements plus OpenAPI using LLMs and RAG, and a separate published prototype generates executable REST API tests from natural-language requirements and OpenAPI. ReqTest's existing APITestGenie comparison covers only two public example APIs and is too small/mixed to establish superiority. Broad algorithmic novelty is unsupported; the literature pass is not yet systematic.

The APITestGenie replication package is now pinned/source-audited at commit `9204e88ed3378a441b656b56686bd8c4c003889c`. Its public package exposes two API examples and a fixed GPT-4o/OpenAI path; the paper reports a larger industrial study whose artifacts are not included in that package. ReqTest's reusable benchmark, recovery, and budget controls are operational differences, but have not been shown to make ReqTest superior to the full APITestGenie system. See [`APITESTGENIE_SOURCE_AUDIT.md`](../evaluation/APITESTGENIE_SOURCE_AUDIT.md).

## Ordered reference-gated portfolio selector (2026-10-12)

ReqTest now accepts two or more complete RESTestBench runs in priority order and selects the first candidate per requirement that passes on the unmutated implementation. On a retrospective 40-case FastAPI portfolio using saved APITestGenie-prompt adaptation runs v4–v6, the selected portfolio matched ReqTest's traceable-to-contract fallback on every per-requirement mutant outcome: 38/40 valid suites and 84/91 mutants killed, with 92.5% requirement-equal-weighted kills. An official RESTestBench replay and source-hash audit reproduced the result; its checker passed. The APITestGenie prompt retry policy had lower simulated inference cost, and golden tests remained stronger (39/40 valid; 88/91 kills). This demonstrates tested selector functionality, not superiority or originality. See the [portfolio report](apitestgenie-attempt-fallback/REPORT.md), [analysis](apitestgenie-attempt-fallback/analysis.json), and [fresh isolated wheel audit](package-audit-20261012-v2/REPORT.md).

## Second-service RAITG confirmation

On FastAPI-restful, ReqTest contract achieved 12/40 valid-on-original tests and killed 10/46 mutants; a same-model RAITG source-grounded run passed 0/40, while RAITG's published Claude source-grounded artifacts passed 9/40 and killed 11/46. Contract minus published source-grounded had a +0.11 percentage-point named requirement–mutant score difference (95% CI −0.98 to +1.36), with +7.5 points validity (CI −5 to +20). Across FastAPI Task Manager and FastAPI-restful (80 requirements total), the service-stratified contract-minus-same-model-RAITG difference was +3.99 points (95% CI +2.76 to +5.27) in requirement–mutant score and +52.5 points (CI +42.5 to +62.5) in validity. The traceable-minus-requirement-only differences were +3.15 points (CI +2.08 to +4.28) and +41.25 validity points (CI +32.5 to +50). This supports an empirical advantage over these exact same-model RAITG runs on two services; it does not show superiority over the published source-grounded artifacts (cross-service CI −4.44 to +3.32) or prove global originality. Four public services pass isolated HTTP bridge smoke checks. See the [FastAPI-restful report](fastapi-restful-confirmation/REPORT.md), [cross-service matched analysis](raitg-cross-service-comparison/REPORT.md), and [same-model amendment](../evaluation/FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_1.md).

## Four-service RAITG extension

A post-hoc full-corpus extension scored the two RAITG services not in the original matched comparison: httpbin (49 requirements, 161 mutants) and Flaskr (43 requirements, 32 mutants). Across all 172 requirements and four services, ReqTest traceable exceeded same-model GPT-OSS RAITG requirement-only by +1.89 percentage points (95% within-service bootstrap CI +1.32 to +2.47) and source-grounded by +1.86 points (+1.33 to +2.40); valid-on-original difference was +32.79 points for both comparisons. Against published RAITG source-grounded artifacts, ReqTest was −1.20 points on score (CI −3.56 to +0.67) and −7.63 points on validity (CI −15.53 to +0.35), so this does not show superiority over the published system. The same-model gains arise alongside zero valid tests from both RAITG prompt arms on httpbin and Flaskr; treat this as a configuration-specific finding, not evidence that RAITG is generally weaker. The corpus is shared benchmark material, the added services are post hoc, and only one model/generation was evaluated. See the [four-service report](raitg-four-service-comparison/REPORT.md), [per-requirement data](raitg-four-service-comparison/per-requirement-metrics.csv), and [frozen protocol](../evaluation/RAITG_REMAINING_APPS_PROTOCOL.md). This extension used $0.4924 of Groq inference and brought the shared project ledger to $4.439866575 at that stage; cumulative spend is updated below.

## GPT-OSS 120B sensitivity replication

The same four-service RAITG corpus was re-evaluated using Groq GPT-OSS 120B for ReqTest traceable and both official RAITG prompt arms. Equal-service requirement-mutant scores were 1.48% for ReqTest, 0.00% for same-model RAITG requirement-only, and 0.02% for same-model source-grounded. The matched score differences were +1.48 points (95% CI +0.99 to +1.99) and +1.47 points (+0.98 to +1.98), but RAITG valid-test rates were only 0.00% and 0.51%. Against published source-grounded artifacts, ReqTest was lower by 2.43 points (−3.38 to −1.52); against published requirement-only the difference was −0.63 points (−1.45 to +0.15). These findings show model/configuration sensitivity and no advantage over the published full artifacts; they do not establish global originality or superiority. The post-hoc evaluation used $1.13318535, bringing the shared ledger to $5.9404542/$20. See the [120B report](raitg-four-service-120b/REPORT.md), [protocol](../evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md), and [analysis](raitg-four-service-120b/analysis.json).

## Same-model RESTestBench comparison

For FastAPI precise requirements 1–5, all three approaches passed the valid implementation for all 5 requirements and killed all 14 specified mutants.

| Approach | Valid service passes | Mutants killed | Inference cost |
|---|---:|---:|---:|
| ReqTest traceable prompt | 5/5 | 14/14 | about $0.0079 |
| RESTestBench golden tests | 5/5 | 14/14 | none |
| RESTestBench single-step prompt, re-run with Groq GPT-OSS 120B | 5/5 | 14/14 | $0.00950625 across requirements 1–5 |
| ReqTest traceable, vague wording on requirement 1 | 1/1 | 2/3 | about $0.0015 |

A second service check on NestJS RealWorld requirement 1 gave the same outcome: ReqTest passed the valid service and killed both requirement mutants (2/2), matching the benchmark golden test (1/1 valid, 2/2 mutants). This is a single requirement and descriptive only. The .NET TodoApp reference container remained unhealthy during setup, so that cross-framework run was stopped and is not scored.

Per-requirement precise scores for ReqTest, golden tests, and the single-step re-run were the same: requirement 1, 3/3; requirement 2, 3/3; requirement 3, 2/2; requirement 4, 3/3; requirement 5, 3/3. The vague requirement 1 survived one mutant that the precise wording's test killed. Since that wording comparison has only one requirement, treat it as descriptive. The single-step method was re-run with the same Groq model and temperature as ReqTest; this is not the model configuration used for RESTestBench's published paper results.

Artifacts are in [ReqTest precise 1](restestbench-reqtest-precise/), [ReqTest precise 2–5](restestbench-reqtest-fastapi-precise-2-5/), [golden tests 1](restestbench-golden-fastapi-1.evaluation.json) and [2–5](restestbench-golden-fastapi-2-5/), and single-step outputs for [requirement 1](restestbench-single-step-groq-fastapi-1/) and [2–5](restestbench-single-step-groq-fastapi-2-5/). The vague run is [here](restestbench-reqtest-vague/). RESTestBench is a closely related prior benchmark and method ([paper](https://arxiv.org/abs/2604.25862), [repository](https://github.com/casablancahotelsoftware/RESTestBench)).


## Seeded NestJS cross-service RESTestBench pilot

A reproducible six-requirement sample from the precise `nestjs-realworld` service was selected with seed 20261010 (IDs 3, 9, 10, 13, 23, 25). All methods used Groq `openai/gpt-oss-120b`, temperature 0, and a 180-second execution timeout. The single-step comparator is RESTestBench's baseline prompt rerun with the matched provider/model, not the published paper's model configuration. The benchmark's official evaluator was rerun after the final executions; its refreshed `evaluation_results.json` matches the raw per-run aggregates shown here. Earlier copied evaluator summaries predated those reruns.

| Method | Valid implementation pass | Mutants killed / listed | Inference cost |
|---|---:|---:|---:|
| ReqTest traceable | 3/6 | 8/16 (8/8 attempted) | $0.01014 |
| RESTestBench single-step, matched Groq rerun | 3/6 | 9/16 (9/9 attempted) | $0.01269 |
| RESTestBench golden tests | 5/6 | 14/16 (14/14 attempted) | none |

Mutants are attempted only when the test passes on the valid service; requirement 23 timed out for ReqTest and golden and is counted as a valid-test failure, not as a mutant kill. ReqTest and single-step each passed 3/6 valid services; across the six paired requirements, valid-pass outcomes are two wins, two losses, and two ties for ReqTest. ReqTest is one mutant behind the matched baseline over the 16 listed mutants and well behind golden tests. This sample does not support superiority.

A post-hoc prompt variant added two safeguards: accept any OpenAPI-documented success status when multiple 2xx codes are listed, and give each HTTP request a 20-second timeout. Across the same six IDs, it passes requirements 3, 9, and 10, versus original ReqTest passing 9, 13, and 25. Aggregate effectiveness is unchanged (3/6 valid passes; 8/16 listed mutants killed) and the matched baseline remains at 3/6 and 9/16. The new prompt fixes the 200-versus-201 cases but loses two prior valid passes, so it offers no aggregate improvement. This was a post-hoc prompt ablation on a single service and is exploratory. Full records and tests are in [the hardened-prompt results](restestbench-nestjs-hardened-prompt/).

The records, generated tests, sample manifest, and computed comparison are in [the seeded NestJS results](restestbench-nestjs-seeded6/). The benchmark checkout reports 29 IDs (1–29) even though its README says 26 requirements; this sample excludes requirement 1 because it was run in the earlier pilot. A Windows process-tree timeout fix was applied to the RESTestBench checkout and is preserved as [a patch](../integrations/restestbench/restestbench-timeout.patch); it prevents timed-out pytest descendants from continuing against later mutant states. The initially copied evaluation summaries were stale because the execution phase was rerun later; the official evaluator has since been rerun on the final execution files and its refreshed summaries agree with the reported counts. A focused, post-hoc prompt change accepting any documented successful status was then evaluated on requirements 3 and 10: requirement 3 improved from failing the valid implementation to passing it and killing 3/3 mutants; requirement 10 timed out at 180 seconds. See [the prompt ablation artifacts](restestbench-nestjs-status-contract/). This two-item result is preliminary and was selected after observing the status-code failures.

## Paired Req2Test prompt pilot

Each condition used the same 40 held-out requirements within a language, Groq `openai/gpt-oss-120b`, temperature zero, and an 80/20 duplicate-resistant split. The RAG corpus was sampled only from training. All scored outputs in the eight arms (Java and PHP; basic, traceable, RAG, and internal-reasoning instruction) passed JSON/schema checks.

| Language | Condition | Evidence support | Reference token F1 | Mean cases |
|---|---|---:|---:|---:|
| Java | Basic | 0.187 | 0.189 | 1.28 |
| Java | Traceable | 0.179 | 0.209 | 1.68 |
| Java | RAG | 0.170 | 0.246 | 3.28 |
| Java | Internal-reasoning instruction | 0.172 | 0.211 | 1.53 |
| PHP | Basic | 0.153 | 0.207 | 2.20 |
| PHP | Traceable | 0.191 | 0.217 | 2.05 |
| PHP | RAG | 0.157 | 0.288 | 3.45 |
| PHP | Internal-reasoning instruction | 0.188 | 0.207 | 1.50 |

RAG increased reference-code token F1 over traceable by 0.037 (paired 95% bootstrap interval 0.016–0.058) in Java and 0.071 (0.053–0.090) in PHP, while adding roughly 1.6 and 1.4 cases per requirement. Its lexical evidence-support proxy was lower in both languages; the PHP difference was −0.034 (−0.061 to −0.008). These measures do not establish semantic correctness: evidence overlap is not entailment, and lexical code F1 is not execution validity. The comparisons are exploratory percentile-bootstrap intervals with no multiplicity correction.

Full outputs and per-case reports are in [Java](req2test-full-pilot-java/) and [PHP](req2test-full-pilot-php/). Two blinded model judges assessed the same 160 artifacts; both favored published RAITG on perceived correctness, with modest cross-model agreement (weighted κ 0.370). These are automated assessments, not human ratings. The 80-item randomized, anonymized human-review packet is in [human-review](human-review/); its unblinding key is separate from the annotation CSV. No independent human ratings have been collected.

## Expanded Req2Test comparison (200 held-out requirements per language)

Traceable and training-only BM25 RAG were paired on 200 Java and 200 PHP held-out requirements each, Groq `openai/gpt-oss-120b`, temperature zero, split seed 29, and 2,000 training examples in each retrieval corpus. All retrieved IDs were confirmed to belong to the corresponding training corpus. The expanded sample overlaps the earlier 40-item pilot by only two IDs in each language; it is reported as its own evaluation, not pooled with that pilot.

| Language | Condition | Schema-valid | Evidence support | Reference-code token F1 | Mean test cases | Mean latency |
|---|---|---:|---:|---:|---:|---:|
| Java | Traceable | 1.000 | 0.195 | 0.204 | 1.29 | 4.31 s |
| Java | RAG | 1.000 | 0.168 | 0.253 | 3.36 | 5.84 s |
| PHP | Traceable | 1.000 | 0.188 | 0.208 | 1.77 | 5.84 s |
| PHP | RAG | 0.996 | 0.173 | 0.300 | 3.58 | 6.22 s |

On paired 10,000-resample percentile bootstraps, RAG increased reference-code token F1 by 0.049 in Java (95% CI 0.039–0.059) and 0.092 in PHP (0.083–0.102). It generated 2.07 more cases in Java (1.865–2.280) and 1.81 more in PHP (1.555–2.065). Evidence-support overlap decreased by 0.027 in Java (−0.039 to −0.016); the PHP difference was −0.016 (−0.033 to 0.0002), whose interval includes zero. Schema-validity difference was zero in Java and −0.004 in PHP (−0.012 to 0). Java latency increased by 1.52 s (1.25–1.80); the PHP difference was 0.39 s (−0.01 to 0.77). No multiplicity adjustment was applied. These are lexical/reference-alignment and format proxies, not semantic correctness or executable test quality; therefore the results support a repeatable trade-off and do not establish RAG superiority.

Full raw outputs, manifests, per-item reports, fallback counts, file hashes, and paired comparisons are saved in [Java](req2test-expanded-200-java/) and [PHP](req2test-expanded-200-php/), with a [combined summary](req2test-expanded-summary.json).

## Second-model Req2Test replication (GPT-OSS 20B)

We repeated the paired 200-item Java/PHP traceable-versus-BM25-RAG experiment on the same held-out IDs with Groq `openai/gpt-oss-20b`, temperature zero, seed 29, and a training-only corpus of 2,000 examples. Each interval is a paired 10,000-resample percentile bootstrap, descriptive and not multiplicity-adjusted.

| Language | Condition | Schema-valid | Evidence support | Reference-code token F1 | Mean cases | Mean latency |
|---|---|---:|---:|---:|---:|---:|
| Java | Traceable | 1.000 | 0.169 | 0.215 | 2.40 | 4.14 s |
| Java | RAG | 0.995 | 0.167 | 0.236 | 4.08 | 5.14 s |
| PHP | Traceable | 0.955 | 0.156 | 0.215 | 2.55 | 5.05 s |
| PHP | RAG | 0.970 | 0.159 | 0.261 | 3.60 | 5.02 s |

RAG increased token F1 by 0.020 in Java (95% CI 0.010–0.030) and 0.045 in PHP (0.033–0.058). It added 1.685 cases in Java (1.380–1.995) and 1.045 in PHP (0.690–1.400). Evidence-support intervals include zero in both languages. Schema validity was 0.5 percentage points lower for Java RAG (CI −1.5 to 0) and 1.5 points higher for PHP RAG (−2.5 to 5.5). Neither metric establishes semantic validity.

The cross-model comparison shows the direction is not uniform: 20B RAG token F1 was 0.017 lower than 120B RAG in Java (95% CI −0.025 to −0.009) and 0.040 lower in PHP (−0.050 to −0.030), while 20B traceable PHP had 4.5 percentage points lower schema validity (−7.5 to −2.0). This indicates model sensitivity, not a robust model-independent advantage. Together with the RESTestBench parity/negative results and close prior work, originality and superiority remain unestablished.

Raw outputs, evaluation reports, paired comparisons, and cross-model comparisons are stored in `results/req2test-expanded-200-java-20b/` and `results/req2test-expanded-200-php-20b/`; the [combined model-stratified summary](req2test-expanded-summary.json) links all artifacts.

## Paired 18-requirement NestJS holdout

After the earlier pilots, we froze an 18-requirement stratified holdout from the remaining public RESTestBench `nestjs-realworld` precise requirements. Contract and traceable used Groq GPT-OSS 20B at temperature 0, with the official generator/executor/evaluator and a 60-second test timeout. The benchmark README describes 26 requirements, but the checkout contains IDs 1–29; the explicit eligible-file frame, sample IDs, source hashes, and sampling seed are recorded in the [sample manifest](restestbench-nestjs-holdout-sample-18.json).

| Strategy | Valid-service passes | Mutants killed / listed | Mutants attempted | Generation cost |
|---|---:|---:|---:|---:|
| Contract | 5/18 | 12/39 (30.8%) | 12/39 | $0.02556 |
| Traceable | 9/18 | 16/39 (41.0%) | 16/39 | $0.02177 |

Both strategies killed every mutant they attempted (12/12 and 16/16 conditional mutation score), but their tests failed on the valid implementation more often than in the earlier FastAPI pilot. Under the preregistered all-listed-mutants score, contract trails by 10.3 percentage points. The equal-weight paired requirement-cluster mean difference is −0.222 (contract minus traceable; 95% percentile bootstrap interval −0.500 to 0.056); the interval includes zero. Contract had 2 valid-pass wins, 6 losses, and 10 ties across requirements. This does not meet the declared advantage criterion and is evidence against claiming contract-strategy superiority. It does not establish field-wide inferiority: this is one service, one model, and one generation per requirement.

Two generation attempts (one in each arm) needed the benchmark's empty-test fallback after inference formatting and repair failed. The benchmark service manager also emitted 30-second health warnings for `localhost` despite the service responding on IPv4; both arms received identical ReqTest localhost-to-IPv4 normalization, and the adapter run produced the same warning while generating. The benchmark's health-probe warning therefore remains a recorded environment/runner issue. All invalid-on-valid test outcomes were retained as failures and their mutants counted as zero kills. Analysis source, full per-case outcomes, hashes, linter audits, and bootstrap output are in the [holdout summary](restestbench-nestjs-holdout-18-summary.json); the frozen [protocol](../evaluation/RESTESTBENCH_NESTJS_HOLDOUT_PROTOCOL.md) and [amendment](../evaluation/RESTESTBENCH_EXPANDED_PROTOCOL_AMENDMENT_2.md) define its interpretation.

## Spend and interpretation

The shared project ledger records **$6.145954875 combined** against the user's $20 total limit. See the [project ledger](groq-budget-total.json) for cumulative recorded inference spend. The initial eight runtime-repair calls cost $0.00544598; the context ablation cost $0.00279315. The paired analyses are [here](restestbench-fastapi-runtime-repair-40/runtime-repair-eight-case-analysis.md) and [here](restestbench-fastapi-runtime-repair-40/context-ablation-analysis.md).

## RESTestBench FastAPI 40-case census

The previously unscored precise FastAPI requirements (IDs 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 20, 21, 22, 24, 27, 29, 30, 31, 32, 33, 34, 36, 38, 39, 41, 42, 43, 46, 48, 49, 50, 51, 52, 53, 55, 56, 60, 61, 62) were evaluated once per method with Groq GPT-OSS 20B at temperature 0 using RESTestBench's official executor and evaluator.

| Method | Valid-service requirement passes | Mutants killed/listed | Conditional mutation score | LLM generation cost |
|---|---:|---:|---:|---:|
| ReqTest contract-aware | 34/40 | 70/91 | 70/73 (95.9%) | $0.04885 |
| ReqTest traceable | 37/40 | 83/91 | 83/85 (97.6%) | $0.04435 |
| RESTestBench golden tests | 39/40 | 88/91 | 88/88 (100%) | $0.00 |

The contract method's lint/repair did not improve this held-out sample: its paired requirement-clustered mutant-kill rate difference from traceable was −0.0875 (95% percentile bootstrap interval −0.2000 to 0.0125; seed 20261010), with valid-test pass outcomes of 1 contract win, 35 ties, and 4 contract losses. The protocol's positive-interval superiority criterion was not met. Generation format was valid for every case; invalid-on-valid tests accounted for the skipped mutations (18 contract, 6 traceable, 3 golden). These results favor traceable and golden over contract for this sample, and do not establish overall superiority or novelty. This was a post-hoc implementation revision on a held-out single-service census; see [protocol](../evaluation/RESTESTBENCH_FASTAPI_UNSCORED_CENSUS_PROTOCOL.md), [sample manifest](restestbench-fastapi-unscored-sample-40.json), [raw runs](restestbench-fastapi-unscored-40/), and [complete machine-readable summary](restestbench-fastapi-unscored-40-summary.json).

## RESTestBench FastAPI precision × strategy factorial extension

A post-hoc matched 2×2 study regenerated the same 40 requirements in their precise and benchmark-provided vague forms using contract-aware and traceable workflows. The regenerated precise cell differs from the earlier census above because each LLM generation is stochastic despite temperature 0; the factorial comparison uses its own matched outputs across all four cells.

| Wording | Method | Valid-test passes | Mutants killed/listed |
|---|---|---:|---:|
| Precise | Contract-aware | 36/40 | 78/91 |
| Precise | Traceable | 34/40 | 80/91 |
| Vague | Contract-aware | 27/40 | 39/91 |
| Vague | Traceable | 29/40 | 32/91 |

The equal-requirement mean contract-minus-traceable kill-rate difference was +2.50 pp for precise wording (95% bootstrap interval −10.00 to +15.00 pp) and +3.75 pp for vague wording (−10.83 to +18.33 pp). The predeclared difference-in-differences estimate was +1.25 pp (−19.17 to +20.83 pp), which spans zero. This exploratory single-service result does not support a precision-moderation effect or workflow superiority. An execution overlap affected requirement 30; it was replayed in isolation, its outcomes were corrected in the evaluator data, and this deviation is documented in the [protocol](../evaluation/RESTESTBENCH_FASTAPI_PRECISION_MODERATION_PROTOCOL.md) and [analysis JSON](restestbench-fastapi-precision-moderation-40/analysis.json). The [frozen sample](restestbench-fastapi-precision-sample-40.json), [analysis script](../evaluation/analyze_restestbench_precision_moderation.py), and [cell outputs](restestbench-fastapi-precision-moderation-40/) make the result reproducible.

The results establish that ReqTest works with public Req2Test and RESTestBench evaluation settings and that its traceable, RAG, human-review, and cost-control workflow is reproducible. Execution comparisons do not show superiority: the latest 40-case FastAPI census favored traceable over contract and golden tests had the best results; the 18-case NestJS holdout also favored traceable, with golden tests ahead. The runtime-repair context ablation found no reliable advantage for requirement/OpenAPI context, and golden tests dominated both repair arms. The potential originality claim remains the integrated software/evaluation workflow identified in the bounded overlap audit, not a new repair method or better test quality. That positioning is provisional and requires broader software searches and independent user evidence. A separate, stratified 80-requirement blinded packet comparing 120B ReqTest tests with RAITG's published full artifacts is staged under [`raitg-four-service-120b/human-review`](raitg-four-service-120b/human-review/). Two blinded automated judges scored the same 160 artifacts; both favored published RAITG on perceived correctness (GPT-OSS 20B: −0.45/5, 95% service-stratified CI −0.725 to −0.1875; Qwen 3.8 27B: −0.6875/5, CI −0.9625 to −0.4125). Cross-model weighted κ was 0.370. This is exploratory automated evidence and does not replace independent human ratings. See the detailed [four-service report](raitg-four-service-120b/REPORT.md) and [cross-judge analysis](raitg-four-service-120b/human-review/auto-judge/analysis.json).

The GPT-OSS correctness ratings were weakly associated with execution outcomes after adjustment for service and artifact condition: rank correlation 0.030 (95% bootstrap CI −0.131 to 0.192) for original-service validity and 0.060 (−0.075 to 0.192) for requirement-attributed mutation score. The Qwen judge produced similarly weak adjusted correlations of 0.039 (−0.131 to 0.212) and 0.013 (−0.137 to 0.168), respectively. This exploratory result reinforces that perceived correctness, execution validity, and mutation detection are separate measures in this sample. It is not evidence validating the judge; two independent human ratings remain outstanding. See [GPT-OSS evidence alignment](raitg-four-service-120b/human-review/auto-judge/evidence-alignment.json) and [Qwen evidence alignment](raitg-four-service-120b/human-review/auto-judge-qwen38/evidence-alignment.json).

## Matched comparison with RAITG v5

On the 40 public FastAPI Task Manager requirements and 54 frozen mutants, ReqTest traceable scored 30/40 valid requirements and killed 22 mutants. In a same-model Groq GPT-OSS 20B replication, RAITG's requirement-only and source-grounded prompts each passed only 2/40 and killed 4/54 and 5/54, respectively; paired bootstrap differences favored ReqTest, but these exact RAITG runs produced many invalid/empty tests. A supplementary same-harness evaluation of RAITG's already-published Claude Sonnet artifacts found 29/40 valid and 53/54 mutants killed for RAITG source-grounded. ReqTest traceable did not show superiority over that arm (paired difference −1.53 percentage points; 95% CI −10.37 to 5.74). This public-corpus extension is post-hoc, one SUT and one model; it supports no global novelty or superiority claim. Detailed protocol, code, generated suites, per-case results, bootstrap analysis, and cost logs: [matched comparison report](raitg-task-manager-comparison/REPORT.md).

## Cached versus runtime OpenAPI ablation

The adapter now retrieves the live OpenAPI document from the configured service when available, records hashes for both live and cached documents, and falls back to the cached document otherwise. On the same five FastAPI requirements with Groq GPT-OSS 20B, temperature zero, the current cached-spec and live-spec arms both passed all 5 valid implementations and killed 12/14 mutants. The cached document labels nullable text fields as objects; the live OpenAPI document resolves these as nullable strings. This behavior adds contract provenance and exposes spec/runtime drift, but did not improve the score in this sample. A historical cached-contract run scored 13/14 mutants, so the current revision does not demonstrate superiority. Per-requirement artifacts and SHA-256 hashes are in the [cached/live report](restestbench-runtime-openapi-ablation.json); reproduce the summary with `python evaluation/summarize_openapi_ablation.py`.

## Matched-model APITestGenie public-example comparison

We reconstructed the public APITestGenie prompt from its replication package and compared it with ReqTest using Groq `openai/gpt-oss-20b`, temperature zero, on the package's PetStore and CatFact requirement examples. This is one generation per arm and case, followed by execution in isolated Node 22 Docker containers. On PetStore, APITestGenie's 3 tests passed; ReqTest traceable passed creation but its dependent retrieval returned 404 (1/2); the initial contract generation failed because it required an unsupplied token, while one static-lint feedback repair passed (1/1). On CatFact, APITestGenie's selected GET tests had 3 passes and 2 failures (array expectations for `/facts` and `/breeds`); two generated POST `/mcp` tests were skipped. ReqTest traceable passed 2/2, its initial contract output used an unresolvable host, and one feedback repair passed 1/1. These tiny, unequal test sets do not constitute a powered comparison; they suggest that contract lint plus one repair can catch specific failure types, not that ReqTest is generally superior to APITestGenie. See the [structured summary](apitestgenie-matched-summary.json), [PetStore artifacts](apitestgenie-petstore-matched/), and [CatFact artifacts](apitestgenie-catfact-matched/).

## Matched-model RESTestBench contract strategy comparison

To isolate the prompt strategy, we reran the same 11 RESTestBench requirements on FastAPI (1–5) and NestJS RealWorld (seeded IDs 3, 9, 10, 13, 23, 25) with Groq GPT-OSS 20B, temperature zero, and compared `traceable` with `contract`. Across services, both arms passed 7/11 valid implementations; traceable killed 20/30 mutants and contract killed 19/30. Ten mutations per arm were skipped because the corresponding NestJS generated test failed on the valid service. On FastAPI, traceable passed 5/5 and killed 14/14; contract passed 5/5 and killed 13/14. On NestJS both passed 2/6 and killed 6/16, though they passed different requirements (#10 for traceable, #25 for contract). Contract generation cost $0.01890 versus $0.01537 for traceable. Part of the contract cost difference came from unnecessary NestJS repair calls triggered by a linter false positive for Python `timeout=` syntax; this detector is now fixed. The result is a small disadvantage in mutation killing with no gain in valid-service passes; it does not support superiority. See the [combined paired report](restestbench-contract-strategy-20b-summary.json), [NestJS detail](restestbench-nestjs-contract-vs-traceable-20b.json), and benchmark runs under `data/cache/RESTestBench/results/`.






## Current evidence and replication boundary (2026-10-11)

The current shared Groq ledger is **$7.400570025/$20** (`results/groq-budget-total.json`). The evaluation remains exploratory. The matched RAITG task-manager repeats and four-service study do not show superiority over the published source-grounded artifact set; RESTestBench cross-service comparisons show inconsistent contract-versus-traceable direction, with golden tests strongest on the cases where available. Automated judges favored published RAITG artifacts, and the 160-item independent human-review packet still has no ratings. ReqTest is now verified as an isolated-install Windows wheel with a working console entry point, offline CLI evaluation/comparison, and pre-transport spending gate. These facts support that the software is runnable and the experiments reproducible; they do not establish a unique scientific method or superiority. Further work needed for a positive claim includes independent human ratings, a confirmatory protocol on an untouched benchmark/service, and a demonstrated outcome advantage against the strongest public comparator. The $20 cap remains enforced by the inference client; no Groq request was made during the 2026-10-11 packaging verification.

## Third 120B seed: repeatability check

## Fresh distribution verification (2026-10-12)

The current source passes **102 tests**. A fresh 63,015-byte wheel (`reqtest-0.1.0-py3-none-any.whl`, SHA-256 `7e2cc32bb792b7b628969b9b4e431c9e0e6080248b6613edbb485f18de8524b1`) built using PEP 517 isolation, installed into a separate target without mandatory dependencies, exposed the installed CLI, and scored one appropriate saved PetStore output with schema and structural traceability scores of 1.0. This confirms a core package path only; it does not establish comparative installability, test-quality superiority, or originality. Detailed [package audit](package-audit-20261012/REPORT.md). No inference call was made; the authoritative Groq ledger remains **$11.173821825/$20** with no pending reservations.

## Third 120B seed: repeatability check

A third generation set on the same 40 RAITG Task Manager requirements/54 mutants again failed to show ReqTest superiority over the fixed published source-grounded tests. ReqTest traceable/contract scores were 6.81%/7.41% versus 8.01% for published RAITG source-grounded; paired intervals included zero (−10.09 to +5.97 pp; −8.84 to +6.11 pp). ReqTest exceeded the same-run RAITG source-grounded generation by point estimates, but intervals also included zero. This is consistent with model/run sensitivity; it does not demonstrate method novelty. Run cost $0.30008025; current project ledger $7.400570025/$20. See [`raitg-task-manager-120b-repeat2/REPORT.md`](raitg-task-manager-120b-repeat2/REPORT.md) and its frozen protocol.

## Two-run, run-level sensitivity synthesis

An exploratory hierarchical bootstrap resampled both generated 120B Task Manager runs and the 40 shared requirements. ReqTest traceable and contract were +1.78 pp (95% CI −0.56 to +4.33) and +2.38 pp (−0.23 to +5.05) versus the same-run RAITG source-grounded generation. Against published source-grounded RAITG, the effects remained −1.20 pp (−10.16 to +6.13) and −0.60 pp (−8.96 to +6.16). Every interval includes zero; two runs on one task set cannot establish superiority or generalization. Analysis code: [`../evaluation/analyze_raitg_120b_two_run_synthesis.py`](../evaluation/analyze_raitg_120b_two_run_synthesis.py); output: [`raitg-task-manager-120b-two-run-synthesis.json`](raitg-task-manager-120b-two-run-synthesis.json).

## Two-run synthesis across both evaluated model sizes

A two-level bootstrap of the two independent Task Manager generation sets per model finds GPT-OSS 20B ReqTest traceable/contract positive versus regenerated RAITG source-grounded prompts (+6.34/+7.06 pp, intervals excluding zero), but not versus the fixed published RAITG source-grounded tests (−1.20/−0.49 pp; intervals include zero). At GPT-OSS 120B, intervals include zero for both same-run and published-artifact comparisons. This is model- and comparator-dependent evidence on one reused service, not broad superiority. See [`raitg-task-manager-two-run-synthesis.md`](raitg-task-manager-two-run-synthesis.md) and its analysis code.

### Alloy benchmark extension: latest evaluation

ReqTest's Alloy module is functional as a generation and scoring workflow, but this evaluation is negative. On the public FM 2026 benchmark, the basic/traceable arms produced 9/258 (3.5%) and 13/258 (5.0%) oracle-valid target instances. The paired valid-rate difference was +1.77 pp (95% model-stratified bootstrap CI −4.38 to +9.90), and one vs zero requirements achieved six oracle-valid cases. Both are far below the public GPT-5 artifact reference (246/258), though that is not a model-matched comparison. This does not show a traceability benefit, superiority, or method novelty; FM 2026 is direct prior art. See [`alloy-formal-evaluation/REPORT.md`](alloy-formal-evaluation/REPORT.md), raw generations, solver input/output tables, and frozen protocol. Full test suite: 72 passed. Cumulative spend: $7.400570025/$20.

### Supplementary 120B Alloy check

A frozen GPT-OSS 120B ablation completed all 86 output-contract generations but reached only 21/258 (basic) and 18/258 (traceable) oracle-valid target instances. Cross-model and within-120B paired intervals include zero; this does not change the conclusion that ReqTest does not show a useful Alloy performance advantage or task novelty. The direct-prior-art and evaluation limits remain in the [full report](alloy-formal-evaluation/REPORT.md). Current spend is $7.400570025/$20.
## GHL-inspired direct comparator update (2026-10-11 continuation)

ReqTest now includes a GHL-inspired two-stage condition and has evaluated it against existing traceable and BM25-RAG outputs on the exact 200-case Java and 200-case PHP GPT-OSS 120B Req2Test holdout. All 400 outputs passed schema validation. The equal-language paired reference-token F1 difference was +0.0186 (95% CI +0.0131 to +0.0244) over traceable and −0.0519 (−0.0582 to −0.0458) versus RAG. GHL reduced evidence-support proxy by 0.019 versus traceable and added 3.47 s average latency; it also used slightly more inference cost than RAG. The result is a single-run lexical-proxy comparison, not semantic correctness; it does not establish superiority. GHL is direct prior art, so this reimplementation is a baseline, not a novel method. See [report](ghl-matched-comparison.md), [analysis JSON](ghl-matched-comparison.json), [frozen protocol](../evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md), and [analyzer](../evaluation/analyze_ghl_matched.py). GHL run cost was $0.8499906; current project spend is **$8.250560625/$20**, leaving **$11.749439375**. No paper has been drafted.

A blinded human-review packet was prepared for a stratified 80-requirement sample (40 each Java/PHP; three conditions; 240 anonymous artifacts per reviewer). It excludes the dataset reference test, provides a frozen four-dimension rubric, and separates the unblinding key. No ratings have yet been collected. See [`../evaluation/GHL_HUMAN_REVIEW_PROTOCOL.md`](../evaluation/GHL_HUMAN_REVIEW_PROTOCOL.md) and `ghl-human-review/`.

### GHL repeatability extension: complete two-run analysis

After the Groq alert was adjusted, all six frozen repeat arms completed at 200 cases per language and condition. Outputs are in `ghl-repeat2/{java,php}/`; the run-aware synthesis is [`ghl-repeatability.json`](ghl-repeatability.json), using 3,000 hierarchical bootstrap replicates over generation runs and paired requirements (seed 20261011). GHL minus traceable equal-language lexical F1 was +0.01860 in run 1 and +0.01292 in run 2; the two-run mean was +0.01576 (95% hierarchical interval +0.00976 to +0.02133). GHL minus RAG was −0.05193 and −0.05118; mean −0.05156 (−0.05608 to −0.04706). The signs repeat across runs, but evaluation uses the same 400 requirements from one synthetic dataset. GHL was slower and its evidence-support proxy was lower than traceable. PHP GHL schema validity was 99.83% in run 2; all other repeated arms were fully schema-valid. These results establish neither semantic correctness nor originality: GHL is a direct prior-art baseline, and its aggregate lexical score remains below RAG. Human ratings remain pending. Project spend at completion was $10.348558125/$20; the model-specific cap was $7.50, and 120B spend ended at $6.8470212. Details and limits: [`../evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md`](../evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md). The earlier partial analysis remains a snapshot of the pre-resume state.

ReqTest preserves interrupted checkpoints and writes explicitly incomplete reports. The 71-case Java RAG prefix, 169-case prefix after its transport interruption, and 43-case PHP GHL prefix remain retained as interruption artifacts, then were resumed without duplicating completed cases. A Windows sharing violation after a provider response exposed missing retry handling on the project budget-ledger commit; the amount was reconciled against model ledgers, and project-ledger replacement now retries transient permission failures. Offline suite: **83 passed**. See [`../evaluation/VALIDATION.md`](../evaluation/VALIDATION.md).

### TestCase-Eval prompt extension: completed

On the 30-problem, 827-wrong-submission public TestCase-Eval subset, direct prompting scored 78.5% C@20 fault coverage versus 71.1% with an additional constraint/boundary-planning instruction. The paired difference was −7.82 pp (95% problem-bootstrap interval −15.31 to −1.37). The single-C@1 estimate favored the instruction but its interval includes zero. The corrected sandbox run covered 600 generated inputs per arm; Java compilation recovery and remaining compiler diagnostics are documented in [`testcase-eval/REPORT.md`](testcase-eval/REPORT.md). This exploratory negative prompt result is not a ranking against the original paper and does not test ReqTest's full requirement-traceability method. TestCase-Eval is direct prior art, so these results do not demonstrate method originality. Project spend is $10.8352629/$20 after two repeated GPT-OSS Q-REST-at PT6 runs and a matched DEFAULT-prompt arm. On the ten Mozilla clusters, DEFAULT scored mean sample F1 0.896, versus 0.860/0.861 in PT6 runs; paired differences were +0.036 [+0.018,+0.054] and +0.035 [+0.010,+0.060]. This is evidence for a prompt-package effect on this specific model and corpus, not a new ReqTest method; the prompt packages are published prior art and DEFAULT was run once. Full suite: 84 passed. Current evidence remains insufficient for broad superiority or originality. No paper draft has been written.

## Latest dependence-aware evaluation status (2026-10-11)

The Q-REST prompt comparison has repeated requirement IDs across its ten folders. The post-hoc two-way cluster analysis gives Mozilla DEFAULT-minus-PT6 intervals [+0.002,+0.077] and [−0.003,+0.086], and BTHS interval [−0.123,+0.078]. The BTHS corpus contains only eight unique requirements. This weakens the sample-only significance claims and does not support a stable cross-corpus advantage. Overall Groq project spend is $10.8845445/$20. Unit suite remains 84 passing tests. No method-level originality or broad superiority has been demonstrated.

With requirement-ID overlap corrected, the fixed-PT6 Mozilla comparison still favors GPT-OSS over published Mistral by +0.148 and +0.149 mean sample F1 (two-way 95% intervals [+0.052,+0.255] and [+0.058,+0.252]). The BTHS cross-model differences have wide intervals spanning zero. This is the strongest current trace-link result, but it compares models/providers using the same prior-art prompt and only supports a bounded Mozilla outcome. It does not establish ReqTest method originality or general superiority.

### HealthWatcher Q-REST extension (2026-10-11)

The same DEFAULT/PT6 GPT-OSS 20B comparison on ten HealthWatcher samples gave mean sample F1 0.819/0.737; published Mistral PT6 was 0.326. Dependence-aware two-way bootstrap differences were +0.082 [+0.022,+0.163] for DEFAULT vs PT6 and +0.493/+0.411 vs Mistral, but the 90 sample observations cover only nine distinct requirement texts. This is a further model-and-prompt evaluation on a small requirement cluster set, not ReqTest method originality. Current project spend: $10.92304005/$20; 84 unit tests pass. No general software superiority has been established.

## AMINA exact-span evidence gate (2026-10-12)

The frozen AMINA evaluation completed 250/250 requirement occurrences (97 unique texts). Pooled precision/recall/F1: published Mistral PT6 0.741/0.804/0.771; same-model GPT-OSS PT6 0.905/0.977/0.940; evidence-output links before gating 0.997/0.845/0.915; after the exact-span gate 0.996/0.819/0.899. The gate lowered its own pre-gate F1 by 0.016 (two-way sample/text cluster bootstrap 95% CI −0.052 to 0.000). It accepted 281/303 emitted link rows, with rejected rows including duplicates and quote mismatches. Same-model PT6 had the highest F1. Because prompt, format, and completion caps differ, this is an exploratory pipeline comparison; it does not establish a causal gate benefit, superiority, or originality. The run-order deviation is documented. Both arms cost $0.109326975; cumulative Groq spend is $11.032367025/$20. The full suite is 87 passing tests, and the wheel was rebuilt and isolated-installed. See [`qrest-trace-link/AMINA_EVIDENCE_REPORT.md`](qrest-trace-link/AMINA_EVIDENCE_REPORT.md) and [`../evaluation/ORIGINALITY_ASSESSMENT.md`](../evaluation/ORIGINALITY_ASSESSMENT.md). No paper draft has been written.

## Fault recovery versus pinned Q-REST-at (2026-10-12; synthetic endpoint)

The source-pinned fault experiment exercises Q-REST-at's actual `to_gpt` method and ReqTest's actual benchmark CLI. In equal-sized four-request batches with an HTTP 503 at request 3, Q-REST-at made 7 requests, including 6 successful responses and 2 replayed successes; ReqTest made 5 requests, persisted two outputs, and resumed with no repeated successful completion. Both recovered all four outputs. Across a post-hoc failure-position sweep from request 1 through 4, Q-REST-at replay counts were 0/1/2/3; ReqTest remained zero. Input cases and success-response schemas were not matched, so this is a bounded operational recovery-work comparison against one exact artifact revision; it says nothing about model quality or performance across the software-testing research field. The initial position was observed before the sensitivity sweep, and no live provider calls or additional cost were involved. See [`recovery-fault-benchmark/REPORT.md`](recovery-fault-benchmark/REPORT.md), its `SENSITIVITY_REPORT.md`, and the protocol/deviation files in `evaluation/`.

### ASSERT source audit and recovery overlap (2026-10-12)

A version-pinned source audit of [ASSERT](https://github.com/responsibleai/ASSERT/tree/49848007ee2d4e208a5cf53a046f4ef164860720) found direct natural-language-specification-to-generated-evaluation overlap and per-case durable inference checkpoints with resume-by-test-case-ID. This makes recovery a shared capability, not evidence of ReqTest distinctiveness. ASSERT was not run in the fault harness. Its 11 declared runtime dependencies versus ReqTest's zero required core dependencies are metadata, not a matched installation/use comparison. No paid inference was made; project spend remains $11.032367025/$20. See [`../evaluation/ASSERT_OPERATIONAL_SOURCE_AUDIT.md`](../evaluation/ASSERT_OPERATIONAL_SOURCE_AUDIT.md). The software evidence does not establish field-wide originality or superiority.

### RAITG source audit: resume and cost controls (2026-10-12)

At the pinned RAITG v5 revision already used in ReqTest comparisons, the upstream runner resumes per-requirement JSON artifacts, but the inspected resume path trusts a parseable file keyed by condition and requirement ID without visibly checking model/prompt/dataset identity. The adapter retries selected transient errors and records token telemetry; the README estimates total spend, but the inspected runner has no hard cumulative USD cap. ReqTest's stricter checkpoint validation and hard cap are measurable implementation differences, not yet evidence of a unique field-level contribution or user benefit. No inference was used; project spend remains $11.032367025/$20. See [`../evaluation/RAITG_OPERATIONAL_SOURCE_AUDIT.md`](../evaluation/RAITG_OPERATIONAL_SOURCE_AUDIT.md).

### Durable pre-request budget reservations

The Groq cost guard now atomically persists and fsyncs a worst-case request reservation before transport. If a response is ambiguous or lacks token usage, the reservation remains charged against the project limit and prevents a follow-up call from treating that spend as free. The `reqtest budget status` and `budget reconcile` commands expose pending cost and allow operator-reviewed resolution with an audit note. A deterministic missing-usage fault injection passed both against source and from the rebuilt isolated wheel; it used a stub only. The full suite passes 91 tests, and the authoritative spend remains $11.032367025/$20. This improves ReqTest's own spend-accounting behavior. Against the inspected ASSERT, RAITG, and RESTifAI revisions, cumulative dollar preflight controls remain an operational distinction, but the feature is not claimed to be unique across the field or to improve generated-test quality. See [`../evaluation/GROQ_PRE_REQUEST_RESERVATION_EVALUATION.md`](../evaluation/GROQ_PRE_REQUEST_RESERVATION_EVALUATION.md) and [`package-smoke-20261012-v4/REPORT.md`](package-smoke-20261012-v4/REPORT.md).

### ASSERT resume-identity check

ASSERT's pinned source hashes the entire test set and invalidates all cached inference if any input row changes. A new source-executed micro-comparison isolated another field: changing only target temperature, then only target system prompt, left the ASSERT fingerprint unchanged; its resume branch consequently keeps already completed IDs. ReqTest's benchmark resume validator rejects a generation-temperature change. This does not establish an overall checkpoint advantage because the tools' settings are not perfectly matched and ReqTest does not fingerprint every prompt/provider detail either. No LLM inference was used. See [`../evaluation/ASSERT_REQTEST_RESUME_IDENTITY_PROTOCOL.md`](../evaluation/ASSERT_REQTEST_RESUME_IDENTITY_PROTOCOL.md) and [`assert-reqtest-resume-identity/REPORT.md`](assert-reqtest-resume-identity/REPORT.md).

### Resume identity over ReqTest source revisions

Benchmark checkpoint metadata now includes a deterministic fingerprint over every `.py` file in the ReqTest package. A synthetic prompt-module change changes the fingerprint and the validator rejects reuse; a compatible incomplete-run test still resumes only missing cases. The full suite passes 92 tests. The rebuilt 57,970-byte wheel passed isolated install, CLI and offline-evaluation checks ([report](package-smoke-20261012-v5/REPORT.md)). This reduces stale reuse across generator-code edits but may invalidate checkpoints after unrelated package-source changes, and it does not cover provider-side model revisions or all external dependencies. It is a reproducibility safeguard, not a test-quality gain or novelty claim. See [`../evaluation/IMPLEMENTATION_FINGERPRINT_PROTOCOL.md`](../evaluation/IMPLEMENTATION_FINGERPRINT_PROTOCOL.md) and [`implementation-fingerprint-evaluation/REPORT.md`](implementation-fingerprint-evaluation/REPORT.md).

### Deterministic checkpoint-identity check

On a frozen one-case test with the RAITG stub backend, changing only the requirement text while keeping its ID and condition caused the pinned RAITG runner to reuse the previous result (one generation call across both runs). ReqTest rejected the checkpoint because its stored case content differed. This is a confirmed operational distinction for these implementations; it does not establish uniqueness, user prevalence, or a test-quality advantage. No paid inference or Groq cost. Protocol, script, and details are in [`../evaluation/RESUME_IDENTITY_COMPARISON_PROTOCOL.md`](../evaluation/RESUME_IDENTITY_COMPARISON_PROTOCOL.md), [`../evaluation/run_resume_identity_comparison.py`](../evaluation/run_resume_identity_comparison.py), and [`resume-identity-comparison/REPORT.md`](resume-identity-comparison/REPORT.md).

### Spend-control source audit

ASSERT's pinned implementation estimates tokens but does not enforce monetary spend; the pinned RAITG runner records tokens without a hard USD cap; RESTifAI accounts callback-derived cost per run and reports an approximately $28 OhSome run in its replication README, with no inspected cumulative cap. ReqTest's supported Groq client reserves cost before inference and enforces the project ceiling. This is a real implementation difference against these artifacts, but uniqueness and quality benefits remain unproven. No new inference was used. See the three operational audits in `evaluation/`.

## Budget-control prior art update (2026-10-12)

Pinned `llm-browser-testkit` source documents global/per-test LLM spend budgets and reporting, so these are not unique ReqTest features. Its source has projected pre-flight budget helpers, but they are marked unused and the runner has no call site; this leaves ReqTest's tested durable pre-transport reservations as a narrower implementation difference, not a priority claim. This software-level distinction does not establish test-quality superiority. See the bounded source assessment in [ORIGINALITY_ASSESSMENT.md](../evaluation/ORIGINALITY_ASSESSMENT.md).

## Validation-gated fallback official replay (2026-10-12)

The validation-gated FastAPI portfolio was replayed through RESTestBench's official generation, execution, and evaluation code using the WSL host-run lifecycle. The fail-closed run checker passed. An independent audit matched all 40 selected test source hashes, 40 reference pass/fail outcomes, and 40 per-requirement mutant-kill sets to the saved choices; the benchmark working Python source tree was restored after mutation execution. The replay scored 38/40 valid suites and 84/91 listed mutants killed (92.5% requirement-equal-weighted kills). Relative to the saved traceable results, fallback's paired estimate was +2.5 percentage points (requirement bootstrap 95% interval [0.0, +7.5]). Five mutants were skipped. This confirms selector/replay integration on an already-examined sample; it is not a prospective superiority test and does not establish method originality. No LLM inference was used; the project ledger remains $11.173821825/$20. See the [replay report](validation-gated-fallback-official-replay.md), [machine audit](validation-gated-fallback-official-replay.json), and [reproduction helper](../integrations/restestbench/run_validation_gated_fallback_replay.sh).
# Vague-wording holdout: 22 unseen FastAPI variants

Completed exploratory evaluation on the complement of prior saved vague-condition runs. ReqTest traceable, ReqTest contract, and an APITestGenie public-prompt adaptation were generated once each with Groq GPT-OSS 20B; reference-only selection prioritized traceable → contract → adapted prompt. The chosen suites were officially replayed and compared with RESTestBench golden tests. All run checkers passed; source hashes and replay outcomes matched the selector's chosen files.

The selector chose 15 traceable suites, 2 contract suites, and 5 zero-score cases. It passed 17/22 reference services and killed 28/47 mutants (64.4% requirement-equal-weighted; 59.6% pooled). Traceable scored 15/22, 26/47 (61.4% requirement-equal-weighted); paired portfolio-minus-traceable difference was +3.03 percentage points, bootstrap 95% interval [0.00, +9.09]. Contract scored 23/47; the prompt adaptation scored 25/47. The interval against traceable includes zero, and the portfolio's conditional mutation-kill rate on reference-passing cases (82.4%) was lower than traceable's (89.7%). Golden tests passed 22/22 and killed 47/47. This supports a narrow reference-validity recovery on this wording slice, not test-quality superiority or method originality. The 22 are unseen vague forms but all requirement intents appeared in prior precise runs.

Three inference arms cost $0.068063775 total. Project spend is $11.2418856/$20, with no pending calls; the Groq alert was not changed. See the [full report](restestbench-fastapi-vague-holdout-22/REPORT.md), [protocol](../evaluation/RESTESTBENCH_FASTAPI_VAGUE_HOLDOUT_PROTOCOL.md), [analysis](restestbench-fastapi-vague-holdout-22/analysis.json), and [coverage audit](restestbench-fastapi-vague-holdout-22/coverage_audit.json).
