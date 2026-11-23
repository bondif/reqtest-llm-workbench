# Q-REST-at prompt-package matched comparison

Frozen before the Groq DEFAULT-arm inference. This directly compares two prompts present in the pinned Q-REST-at repository on the same model, cases, data, and scoring procedure. Q-REST-at's later PT1 template is not present in this pinned repository; do not describe DEFAULT as PT1.

## Question and conditions

Does Q-REST-at's structured PT6 prompt package change trace-link quality relative to its `default` prompt package when both are run using the same Groq model on the same ten Mozilla samples?

- Dataset: 250 requirements, sample-specific complete test catalogues, 5,300 binary candidate pairs, pinned Q-REST-at commit `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`.
- DEFAULT: exact pinned `prompts/system/list/default.txt` and `prompts/user/list/default.txt` files.
- PT6: exact pinned `prompts/system/list/PT6.txt` and `prompts/user/list/PT6.txt` files. There are two completed PT6 repetitions.
- Model and decoding: Groq `openai/gpt-oss-20b`, temperature 0.1, reasoning effort `low`, maximum 512 completion tokens, no RAG and no chain-of-thought collection.
- Same requirement/test CSV fields and candidate catalogues across conditions. Only system/user prompt templates change.
- Requirement data are serialized with `json.dumps(..., ensure_ascii=False)` and test catalogues with `json.dumps(..., ensure_ascii=False, indent=2)` for both arms; these are inserted into the pinned templates unchanged.
- Incremental model allowance: $0.25. Project-wide cap remains $20, enforced by `reqtest.llm.ChatCompletions`.

## Analysis

Primary outcome is equal-sample mean binary link F1, compared with PT6 run 1 and PT6 run 2 separately. For each comparison, use paired bootstrap resampling of the ten sample folders (10,000 replicates; seed 20261014). Also report per-sample differences, pooled precision/recall/F1, exact-set agreement and Jaccard at the requirement level, valid-output rate, unknown IDs, latency, tokens, and costs. Do not pool 250 requirements as independent clusters. PT6's two runs are reported separately; DEFAULT has one run, so no stochastic replication is available for it.

This is a same-model prompt/package comparison, not a new LLM method or an external software-product competition. Prompt effects in requirement-test linking have prior art; results establish performance evidence only for this model and corpus.
