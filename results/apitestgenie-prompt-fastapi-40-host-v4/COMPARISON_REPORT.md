# APITestGenie-prompt-derived 40-case comparison

This is a same-model comparison of an adapted public APITestGenie prompt template, not a reproduction of APITestGenie's full paper system. The protocol and limitations are documented in `evaluation/APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md`.

## Results

| Condition | Requirements passing on valid service | Requirement-equal-weighted kill rate | Raw mutants killed | Conditional kill rate among valid suites |
|---|---:|---:|---:|---:|
| APITestGenie prompt-derived | 33/40 (82.5%) | 80.0% | 73/91 | 97.3% (73/75) |
| ReqTest traceable | 37/40 (92.5%) | 90.0% | 83/91 | 97.6% (83/85) |
| ReqTest contract (secondary) | 34/40 (85.0%) | 81.2% | 70/91 | 95.9% (70/73) |
| RESTestBench golden (reference) | 39/40 (97.5%) | 97.5% | 88/91 | 100.0% (88/88) |

Primary paired contrast (ReqTest traceable minus APITestGenie prompt-derived): +10.0%; requirement bootstrap 95% CI [+0.0%, +22.5%] (10,000 resamples; seed 20261012). Valid-suite-rate difference: +10.0%.

## Interpretation

The prespecified narrow comparison criterion is met if the paired interval is entirely above zero and ReqTest's valid-suite rate is no lower. This run does not meet that narrow criterion: the paired interval includes zero. It does not establish methodological originality, a general advantage, or superiority over APITestGenie's full RAG-enabled, multi-attempt system or its industrial study.

The prompt-derived condition generated 40 suites. Its failure-on-valid cases remain in the denominator and receive zero kills under the official scoring rule. The conditional kill rate is diagnostic only and must not replace the primary score. Contract and golden comparisons are secondary/reference results, not post-hoc primary selection.

The prompt-derived arm used 40 Groq calls with openai/gpt-oss-20b at temperature 0.0; actual charged cost was $0.03539340. The project ledger records $11.10483053 of its $20.00 cap. Input/completion tokens: 205,284/66,657. Mean reported request latency was 3.37 seconds; aggregate runner generation time was 136.9 seconds.

## Reproduction

Run `python evaluation/analyze_apitestgenie_fastapi_40.py` from the project root. The machine-readable results, bootstrap metadata, input hashes, and per-requirement values are in `COMPARISON_REPORT.json`.
