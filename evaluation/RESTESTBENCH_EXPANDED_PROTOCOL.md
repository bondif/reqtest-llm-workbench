# Expanded RESTestBench protocol (preregistered before generation)

Date: 2026-10-10. Dataset: the public RESTestBench FastAPI precise requirements. This is a confirmatory extension of the earlier 11-item exploratory comparison between ReqTest's `contract` strategy and its same-model `traceable` control.

## Sample

Use 18 previously unscored requirements (IDs 12, 18, 19, 23, 25, 26, 28, 35, 37, 40, 44, 45, 47, 54, 57, 58, 59, 63). Select six requirements from each stratum by number of listed mutants (exactly 1, exactly 2, and 3 or more), sampling without replacement using Python `random.Random(20261010)` over numerically sorted ID lists, excluding IDs 1–5 used in the first FastAPI comparison. Save the selected IDs and per-requirement mutant counts in the accompanying manifest.

## Conditions and procedure

Compare `contract` against `traceable`, both with Groq `openai/gpt-oss-20b`, temperature 0, exact same requirement text, RESTestBench version, service image, runtime OpenAPI access, and 60-second test timeout. Each arm generates once per requirement and runs tests on the valid service and requirement-specific mutants through the official RESTestBench runner. Both arms run sequentially in one benchmark invocation; generation order follows the tool list. Contract's runtime schema retrieval, operation selection, static checks, and one repair are components of the software workflow and are not isolated causal treatments in this comparison.

## Outcomes and analysis

Primary outcome: mutation score, killed / attempted listed mutants, counting a requirement only if its test passes the valid implementation; report valid-pass rate separately as a guard against invalid over-assertion. Report per-requirement paired outcomes and paired differences, not just pooled rates. Report Wilson 95% intervals for valid-pass rates and a requirement-cluster bootstrap interval for paired mutation-score difference (10,000 resamples, fixed analysis seed 20261010); each requirement is the resampling unit. Also report generation cost, retries, static findings, timeouts, excluded/unattempted mutants, and all generated-source/spec hashes. Do not infer superiority solely from a confidence interval including/excluding zero: the small n and one-service scope remain explicit.

## Decision rule

Evidence for a narrow effectiveness advantage requires the contract arm to have a higher paired mutation score while preserving or improving valid-pass rate, with the paired 95% bootstrap interval above zero; otherwise report no demonstrated advantage or a trade-off. This experiment cannot establish algorithmic or field-wide originality; originality requires a current literature/software search and comparison against close public tools.
