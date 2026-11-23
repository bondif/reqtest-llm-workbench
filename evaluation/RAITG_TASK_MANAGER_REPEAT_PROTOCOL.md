# RAITG Task Manager independent generation repeat protocol

**Status:** frozen before any repeat-generation inference. **Date:** 2026-10-11. This is an exploratory repeat of the existing matched comparison on the same public RAITG v5 corpus, not an independent dataset or confirmatory holdout.

## Purpose and design

The existing comparison used one generation per requirement and found mixed results: ReqTest beat same-model GPT-OSS 20B RAITG prompt runs but did not demonstrate superiority over RAITG's published source-grounded artifacts. This repeat asks whether the ReqTest arm scores and the paired contrast against the published artifacts are stable under a second independent set of inference outputs.

Use the same frozen 40 Task Manager requirements, 54 mutants, SUT, scorer, environment, official RAITG prompt+verifier arms, and ReqTest traceable/contract workflows documented in `RAITG_MATCHED_FASTAPI_TASK_MANAGER_PROTOCOL.md`. Generate all four arms again using Groq `openai/gpt-oss-20b`, temperature 0, with the same one-generation and at-most-one-repair policy. Do not tune prompts, drop cases, or edit generated test code. Score the new outputs independently against all mutants and the unmodified service. Retain published RAITG artifacts only as a fixed external reference; label this comparison exploratory because that reference was already examined.

## Outcomes

Primary descriptive outcomes are per-arm all-mutant requirement-cluster kill rate and valid-on-original rate. Report paired requirement-level differences from published source-grounded and requirement-only artifacts with percentile bootstrap intervals (10,000 resamples, seed 20261011), plus per-case win/tie/loss. Also report generation costs, call counts, invalid output, and repair counts. A positive interval is not by itself proof of superiority: this is a same-corpus repeat without independent requirements or services. Do not pool these repeat generations with prior generations as if they were independent cases. Report each generation replicate separately and compare estimate direction and interval overlap descriptively.

## Spending and stop rule

The hard project cap is $20. Before inference the shared total was $6.168614025, leaving $13.831385975. This repeat has an additional GPT-OSS 20B subcap of $0.50. Every call must pass through ReqTest's shared budget gate. Stop immediately if that subcap or project cap would be exceeded. No other provider or training is allowed.

## Reproducibility

Use `REQTEST_RAITG_RESULT_DIR=results/raitg-task-manager-repeat-20b` for isolated outputs and `REQTEST_RAITG_EXTENSION_CAP_USD=0.50` for the generation command. The runner records sample hashes, generated-output hashes, scores, and cost metadata. Analyze this directory independently with the same output-root variable. If any arm is incomplete at the cost cap, do not score it as a complete replicate; label it incomplete and report costs.
