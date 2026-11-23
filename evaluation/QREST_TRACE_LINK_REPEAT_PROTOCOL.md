# Q-REST-at trace-link second-run repeatability protocol

Frozen before the second ReqTest generation run. This extension replicates the first Groq arm without changing its cases, prompts, model, decoding settings, parser, or budget ledger. It is a repeatability check, not an independent benchmark or confirmatory method comparison.

## Conditions

- Dataset: same ten pinned Q-REST-at Mozilla samples and same 250 requirement/catalogue inputs described in `QREST_TRACE_LINK_PROTOCOL.md`.
- Model/provider: Groq `openai/gpt-oss-20b`; same PT6 system/user prompt, temperature 0.1, reasoning effort `low`, maximum 512 completion tokens.
- Run 2 uses fresh inference calls for all 250 cases. Run 1 outputs remain unchanged and are not used as cached outputs.
- Incremental model allowance: $0.25. Project ceiling: $20. The cost client reserves the full input byte upper bound and output ceiling before calls; it stops before exceeding either limit.

## Analysis

Score each generation run against the same gold links. Report run-specific equal-sample mean F1, pooled F1, precision, recall, validity, unknown IDs, and cost. Also report the case-level prediction agreement and the ten sample-level F1 differences between runs. Keep run-specific bootstrap intervals separate; do not treat the 500 outputs as 500 independent cases, and do not pool run-specific intervals into a claim of confirmatory significance. Compare both runs descriptively with the fixed published Q-REST-at Mistral predictions. A two-run sample is too small to characterize stochastic variability generally.

No change to the software method is being claimed or tested by this repeatability extension.
