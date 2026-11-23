# GHL-inspired matched Req2Test comparison

Status: frozen before the new generation run. Date: 2026-10-11.

## Question

On the same public Req2Test holdout and same inference model, does a two-stage test-design-technique planning condition change output structure and lexical reference alignment relative to the already-completed traceable and BM25-RAG runs?

This is a method-inspired reimplementation of GHL, not a replication of Masuda et al. Their unit of input is a full requirement document and their unit of output is natural-language high-level cases. Here each Req2Test record is a single requirement and ReqTest emits structured test specs and source code. The article’s Bluetooth/Mozilla documents, prompts, GPT-4o model, embedding model, and outputs are not used in this matched comparison.

## Data and paired artifacts

- Dataset: public `centertest/req2test`, cached at `data/cache/req2test.parquet`, SHA-256 `62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81`.
- Cases: 200 Java and 200 PHP records each, selected from the same normalized-text SHA-256 80/20 split with seed 29, sampled with the existing reservoir procedure.
- Before inference, a local check regenerated both holdouts and verified exact ordered ID equality with the saved traceable arms. Both checks passed (`200/200` IDs for each language).
- Paired comparison outputs: prior GPT-OSS 120B `traceable` and `rag` artifacts in `results/req2test-expanded-200-{java,php}/`; new GHL-inspired output will be written to the same language directories.

## Conditions and settings

- GHL-inspired two-stage: first infer up to six requirement-justified test-design techniques; then generate the structured ReqTest artifact using that list as an explicit checklist. Planning output is retained in each JSONL record. No hidden chain-of-thought is requested or evaluated.
- Comparators: previously generated `traceable` and `rag` arms, same dataset, exact IDs, `openai/gpt-oss-120b` through Groq, and temperature 0.
- Completion allowance: 8,192 tokens per model call. The cumulative GPT-OSS 120B model cap for this run is $10.00; the project hard cap is $20.00. The run is permitted only while both ReqTest guards accept each request reservation.
- No benchmark outcomes may be used to revise the prompt or scoring choices in this run.

## Outcomes and analysis

Use ReqTest’s existing saved-output evaluator unchanged. Report JSON/schema validity, requirement-ID structure, evidence checks, assertion presence, number of cases, latency, token use, and lexical token F1 against the dataset test implementation. The primary comparison is paired reference token F1; structural validity and token/cost/latency are secondary. Compute paired percentile-bootstrap intervals within each language and on the equal-language pooled sample; the pooled result is descriptive, and the two language strata remain visible. Compare GHL-inspired separately with traceable and RAG on the identical case IDs.

These measures are structural and lexical proxies. Req2Test references are not an independent oracle for semantic correctness, and this experiment has no human ratings or executable service outcome. Do not interpret lexical F1 or ID echo as correctness, semantic coverage, or proof of superiority. It is an exploratory, single-run, same-model benchmark on two languages from one dataset. No global novelty claim follows from a positive outcome.

## Run commands

```powershell
python -m reqtest.cli benchmark data/cache/req2test.parquet --language java --strategies ghl --model openai/gpt-oss-120b --seed 29 --limit 200 --temperature 0 --max-completion-tokens 8192 --max-cost-usd 10 --out results/req2test-expanded-200-java
python -m reqtest.cli benchmark data/cache/req2test.parquet --language php --strategies ghl --model openai/gpt-oss-120b --seed 29 --limit 200 --temperature 0 --max-completion-tokens 8192 --max-cost-usd 10 --out results/req2test-expanded-200-php
```

Do not run again over the same holdout and call it an independent replication. Preserve raw generations, run reports, spend ledger, and a separate analysis manifest with hashes.

## Frozen repeatability extension (before repeat inference)

Date: 2026-10-11. The first GHL result was conditional on one set of stochastic API outputs, and it is not valid to treat 200 cases as 200 independent model runs. This extension therefore repeats **all three** conditions (traceable, BM25-RAG, GHL-inspired) once on the same frozen 200 Java and 200 PHP records. The repeated API generation is a second run, not a new sample of requirements and not a confirmatory test on an untouched benchmark. No prompt, schema, model, temperature, dataset, split, seed, retrieval corpus policy, or primary metric is changed. The additional outputs are written under `results/ghl-repeat2/{java,php}/` and must not overwrite run 1.

The run-level unit is generation run; cases remain paired within each run and language. Report each run separately and an equal-language mean. Any synthesis over two runs must resample runs as well as paired requirements and be labeled exploratory (two run clusters cannot establish a population-level method effect). Report per-case within-condition repeat agreement and do not count repeated generations as extra independent requirements. Compare the repeat's paired condition differences to run 1, including direction consistency and interval overlap. This extension is intended to estimate API-output sensitivity and check whether the negative GHL-vs-RAG result persists; it does not upgrade the original design to a confirmatory superiority study.

Budget: use the software's cumulative per-model cap of $7.50 (GPT-OSS 120B ledger total, including earlier project runs), plus the shared $20 project guard. At the frozen starting model spend of $4.7490237, this permits at most $2.7509763 of additional GPT-OSS 120B inference. The two language batches together are expected to cost roughly $2.13 using run-1 observed costs; all model requests reserve estimated prompt and completion cost before transport. Abort if the shared ledger does not allow a reservation. No retries beyond the software's existing structured-output fallback behavior. A preliminary invocation with `--max-cost-usd 3` was correctly refused before transport because it is a cumulative model cap below the already-recorded $4.7490237; no inference or cost occurred. The cap below is corrected to the cumulative value:

```powershell
python -m reqtest.cli benchmark data/cache/req2test.parquet --language java --strategies traceable rag ghl --model openai/gpt-oss-120b --seed 29 --limit 200 --temperature 0 --max-completion-tokens 8192 --max-cost-usd 7.5 --out results/ghl-repeat2/java
python -m reqtest.cli benchmark data/cache/req2test.parquet --language php --strategies traceable rag ghl --model openai/gpt-oss-120b --seed 29 --limit 200 --temperature 0 --max-completion-tokens 8192 --max-cost-usd 7.5 --out results/ghl-repeat2/php
```

## Repeatability extension execution record

The Java traceable repeat completed 200/200 and all 200 passed the local output-schema check. Its reference-token F1 was 0.2118 versus 0.2039 in run 1; paired run-2 minus run-1 mean was +0.00794 (case-bootstrap 95% interval +0.00085 to +0.01509). Only 53% of cases improved, one tied. The two runs had 0/200 exact raw-response matches, 0/200 exact code matches, and 0/200 exact structured-case-list matches; mean `SequenceMatcher` character similarity was 0.325 for code and 0.357 for case lists (descriptive string diagnostics, not semantic similarity). Thus schema compliance repeated, while generated content was variable. This describes one condition on one repeated Java sample; it is not an across-method result, and the case-only interval does not account for run-level uncertainty.

At the first interruption, the Java RAG JSONL held 71 streamed cases. Following the user's alert adjustment, the run resumed from checkpoints using Groq only. A later transport interruption at 169 Java RAG cases was also resumed without duplicating completed IDs. All six repeated arms ultimately completed with 200 cases each; a transient Windows sharing violation during project-ledger replacement was reconciled from the model ledgers and external-cost entries, and ledger commits now retry transient replacement errors. The project spend at completion is recorded in `results/groq-budget-total.json` and the run artifact manifest. The original interrupted prefixes remain labeled incomplete and are not used for comparisons.

Run-aware synthesis was computed with 3,000 hierarchical bootstrap replicates (seed 20261011) and is saved in `results/ghl-repeatability.json`. For GHL minus traceable, the equal-language mean lexical reference-token F1 difference was +0.01860 in run 1 and +0.01292 in run 2; the two-run mean was +0.01576 (hierarchical 95% interval +0.00976 to +0.02133). For GHL minus RAG, the difference was −0.05193 in run 1 and −0.05118 in run 2; the two-run mean was −0.05156 (95% interval −0.05608 to −0.04706). GHL also had lower evidence-support proxy than traceable in both runs (two-run mean −0.02557, 95% interval −0.03798 to −0.01422) and higher latency (two-run mean +3.63 s). Java GHL schema validity was 100% in both runs; PHP GHL was 100% in run 1 and 99.83% in run 2. These are repeatability-sensitive lexical/structural outcomes on the same two language samples, not independent replication, semantic correctness, or evidence that the GHL reimplementation is original. Human ratings remain pending.

## Execution record

Completed 2026-10-11: 200/200 Java and 200/200 PHP cases; all 400 GHL outputs passed the evaluator's output-schema check. Paired IDs, requirement text, reference tests, model, seed, and dataset hash were validated by `evaluation/analyze_ghl_matched.py`. Inference cost attributed to this GHL run was $0.4086996 (Java) plus $0.4412910 (PHP), $0.8499906 total. Project ledger rose from $7.400570025 to $8.250560625/$20. Final paired estimates and their limits are in [`../results/ghl-matched-comparison.md`](../results/ghl-matched-comparison.md) and JSON. This run shows a small lexical-reference F1 improvement over traceable, but a clear reduction versus RAG; it provides no semantic correctness or originality evidence.
