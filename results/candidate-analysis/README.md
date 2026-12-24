# Candidate selection and assertion evidence

[Summary](summary.json) | [One row per additional pair](pairs.csv) | [Evidence and rubric](packet.json) | [Automated labels](labels/) | [Recovered T4 runs](recovered-message/)

## What changes with the number of eligible tests?

The published prompt requests a single function. Basic requests a suite. Each also gives other instructions. These comparisons cannot isolate the effect of asking for more functions. The original matched analysis and all candidate limits are exploratory.

| Model | Planned per prompt | Published at all limits | Basic strict | Basic rejected files with candidates / rejected | Eligible nodes | Basic at one | Two | Three | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-OSS 20B | 96 | 55 | 63 | 10/16 | 25 | 71.08 | 75.50 | 76.25 | 77 |
| GPT-OSS 120B | 96 | 69 | 58 | 6/17 | 8 | 62.00 | 62.00 | 62.00 | 62 |
| GPT-OSS pooled | 192 | 124 | 121 | 16/33 | 33 | 133.08 | 137.50 | 138.25 | 139 |
| Qwen on new services | 32 | 16 | 9 | 22/23 | 155 | 12.68 | 15.68 | 18.04 | 25 |

None of the 32 original or 15 Qwen rejected published files had an eligible node. The published minus basic gap shifts toward basic by construction once only basic can add detections and strict passes retain the same hits. No GPT-OSS model changes leaders separately. Under equally weighted pooling, both original gaps are below ten points in absolute value. For Qwen the expected leader under the recorded order changes between two and three. The strict Qwen pair counts are 5 both, 11 published only, 4 basic only and 12 neither. Their paired sample deviation is 0.659.

For each rejected file, use the full replay to identify n nodes with a clean reference pass and an observed assertion. Sample b = min(k,n) without replacement before seeing any fault outcomes. For a mutant with d detecting nodes, the chance of selecting at least one is 1 − C(n−d,b)/C(n,b), with impossible draws counted as zero. Empty files contribute zero. Sum over mutants and add the fixed strict total. Calculations use exact fractions before conversion to JSON numbers. The same sample can expose multiple mutants. This is expected access to recorded detections in the original order. It does not simulate subset execution, informed selection or time spent reading tests.

## Sensitivity to the evidence required

The published prompt stays at 16 Qwen detections. For basic, keep the nine strict detections and every eligible test in the original pool. Change only the number of qualifying detectors per mutant. The last detection row requires the selected detector to reproduce alone and the **original pair** to have been screened as direct. That classification need not apply to each test in a pair.

| Basic outcome | k = 1 | k = 2 | k = 3 | k = 4 | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| Recorded order | 12.68 | 15.68 | 18.04 | 19.77 | 25 |
| Also reproduced alone | 12.23 | 14.91 | 17.05 | 18.64 | 24 |
| Also reproduced alone and screened direct | 11.63 | 13.81 | 15.55 | 16.84 | 22 |
| Eligible tests inspected | 22 | 43 | 64 | 84 | 155 |

Each inspection count sums min(k,n) across rejected files, counting each test once. The original and isolated totals first exceed 16 at three. Requiring a direct classification as well moves this to four. Counts describe uniform sampling of recorded outcomes. They exclude the effort of handling accepted files and do not measure time or performance at equal effort.

### How the inspection threshold depends on the service

For Qwen, the threshold is the smallest limit per rejected file at which basic has a higher expected detection rate than the published prompt. A zero means basic already leads before inspection. A tie never counts as a lead. The two prompts use the same set of intents. The following exploratory analysis uses the saved test outcomes.

| Criteria for additional credit | Pooled | Warehouse | Library | Thresholds after omitting one intent |
| --- | ---: | ---: | ---: | --- |
| Recorded order | 3 | 0 | 4 | 2 in 8 omissions, 3 in 24 |
| Also reproduced alone | 3 | 0 | 6 | 2 in 2, 3 in 29, 4 in 1 |
| Also reproduced alone and screened direct | 4 | 0 | No lead | 3 in 8, 4 in 22, 5 in 2 |

On Warehouse, basic led by 9 to 8 under strict scoring. On Library, it began at 0 against 8. With both extra checks it could only tie at 8 after exhaustive inspection. The pooled threshold of four therefore cannot serve as an inspection rule for a new application.

Each of the 32 omissions removes the same intent from both prompts. We average the remaining rates within each service and give each service half the weight. The counts describe sensitivity to this sample. They are not probabilities for a future application.

In `business.threshold_sensitivity` in [summary.json](summary.json), `first_lead` is null when basic never leads. The arrays `gap_by_limit` start at zero inspections and give the published rate minus the basic rate as a fraction of planned pairs. A negative gap indicates a basic lead. The script tests the sign using exact fractions. The `omit_one` entries give the threshold for each omitted intent.

### From tests to detections

Across 32 calls per prompt, published produced 32 recognized test definitions, no file with multiple definitions, 17 strict passes and 16 strict detections. Basic produced 325 definitions, 31 files with multiple definitions, nine strict passes and nine strict detections. Only basic had eligible tests in rejected files. All 16 gains therefore come from the pool of 155 eligible tests.

Across both experiments 50 distinct tests in rejected files detected at least one mutant. These tests made 60 test and mutant combinations in 47 credited file and mutant pairs. Of the 60 combinations, 52 reproduced, seven failed the isolated reference check and one missed the mutant. At least one original detecting test reproduced in 43 pairs and reached the same failing line in 42. A line can execute with different values. In W05 the duplicate order assertion expecting 409 reproduced. The other user's order assertion expecting 201 only exposed the fault in the full file. W05 therefore has one qualifying detector in isolation and two in the recorded order.

## Model weights and repeated calls

With weight w on GPT-OSS 20B and the rest on 120B, the published minus basic differences per 96 pairs are 11 − 19w under strict scoring and 7 − 29w under matching. The leading prompt changes only for 7/29 < w < 11/19. One rule ties at each boundary. Across the 128 original groups of three calls, 86 produced three distinct source digests, 30 produced two and 12 produced one. Strict scores varied in 34 groups. All calls stay in the estimates and whole intents remain the resampling unit.

## Interpreting the evidence

The CSV groups all detecting tests by suite and mutant. Parallel fields use the same order separated by a vertical bar. The packet links full sources, operation names indexed by intent, predicate text resolved from the failing line, targets, failure reports and fresh reference outcomes. An isolation loss is evidence of sensitivity to context. It does not establish a unique cause.

Two automated Groq calls per pair used GPT-OSS 20B and 120B with the same rubric, temperature zero and low reasoning effort. Each model saw the requirement, operation, fault, failure evidence and source. Both called all 47 pairs direct. Agreement on a single class cannot validate the labels. No human labels were collected.

A separate exploratory source screen records whether at least one failing predicate checks a relevant status or field on the intended operation or follow-up read. This narrow test does not require every step, input value or fixture to match. The screen function in [candidate_limits.py](../../evaluation/prospective/candidate_limits.py) encodes exceptions specific to this archive. It is not a general classifier. It retains 27 direct candidates among 31 original gains and 14 among 16 Qwen gains. The six exceptions are inspectable.

* A03 checks retention when tags are omitted instead of replacing them.
* A27, A29 and A31 search an entire response. All three pass the reference in isolation and miss the separate message variant. Field specificity is ambiguous, especially where wording leaves the field open.
* A34 checks renewal and return instead of reading the loan.
* A41 fails on Amy's checkout in the full file at line 68. In isolation the same node fails on Sam's later checkout at line 76. The screen classifies the original failure as indirect.

The 31 original gains repeat exposures to faults that each prompt already detected somewhere under strict scoring. All 18 basic gains reproduce alone. The three original losses were traceable. Qwen retains 15 of 16 additional pairs after losing L06. Keeping strict totals fixed gives 24 basic detections. Excluding L05 gives 23, and also excluding the indirect full run assertion in L14 gives 22. The published total stays at 16. Only additional detections underwent these checks. No inference about comparative semantic accuracy follows.

## Rebuild offline

From the software root, use Python without optimization. The first command verifies the packet against sources. The second also checks prompt digests, recomputes the curves and joins each isolated failure line. It does not execute generated code.

~~~bash
python evaluation/prospective/pair_audit.py check --out results/candidate-analysis
python evaluation/prospective/candidate_limits.py --out results/candidate-analysis
python evaluation/prospective/verify_artifacts.py --out results/candidate-analysis --check
~~~

To repeat the isolated T4 probe in a new directory, inspect untrusted sources first and build the [offline execution image](../../evaluation/prospective/README.md). The command runs without network access and uses the variant from the existing calibration.

~~~bash
python evaluation/prospective/recovered_message.py --out results/new-t4
~~~

Optional fresh automated readings use a separate directory and require GROQ_API_KEY. Keep the key outside all execution containers. Model responses can change. The archived analysis uses the saved responses.

~~~bash
python evaluation/prospective/pair_audit.py prepare --out results/new-labels
python evaluation/prospective/pair_audit.py infer --out results/new-labels
~~~
