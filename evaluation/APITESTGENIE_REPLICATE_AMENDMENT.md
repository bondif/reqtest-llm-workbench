# APITestGenie prompt arm: independent-generation replication amendment

Frozen before inference on 2026-10-12. This amendment extends the corrected canonical-loopback v4 prompt-derived arm with two further independent full 40-case generations (v5, v6). It does not modify v4 or select among candidate suites.

## Motivation and estimand

The published APITestGenie study reports three independent generation attempts per requirement, while v4 used one. Three complete same-protocol runs allow us to report the distribution of this adapter's single-attempt performance and the pooled script-level pass rate across the three runs. They do not reproduce the published method: our adapter uses Python/pytest, Groq GPT-OSS 20B, one prompt call per run, no RAG for this small spec, and RESTestBench's execution-based oracle. No suite is selected by looking at mutant results. All three attempts are reported separately; descriptive aggregates do not replace per-run results.

## Frozen protocol

- Exact 40 requirement IDs and 91 mutants from `restestbench-fastapi-unscored-sample-40.json`.
- Same pinned RESTestBench FastAPI service, host-run lifecycle, generation adapter, official execution and scoring, 60-second timeout, canonical `127.0.0.1`, and prior v4 prompt setup.
- Same Groq `openai/gpt-oss-20b`, temperature 0, one independent inference call per requirement; no RAG, repair, retry, or best-of selection.
- Fresh output and per-arm ledger paths `results/apitestgenie-prompt-fastapi-40-host-v5/` with `results/groq-budget-ledger-apitestgenie-prompt-40-v5.json`, and corresponding v6 paths.
- Per-arm cap $0.50, shared project hard limit remains $20. Stop before launching a run if shared headroom is less than the arm cap plus one pending maximum request reservation.
- Each run must pass `integrations/restestbench/check_run.py` before it is included.
- Report valid-suite rate, requirement-equal-weighted mutant kill rate, pooled test-level killed/total, skips, call/token/cost totals, and hashes separately for all runs. The pooled three-run ratio is descriptive and is not a replacement for requirement-level paired comparisons.

## Interpretation limits

This is a robustness extension for an adapted prompt baseline, not a direct comparison to the full APITestGenie system or a reproduction of its manually assessed semantics, model, RAG, and industrial services. Temperature zero may make nominally separate calls less diverse. The three generations are clustered within the same 40 requirements and one service. No algorithmic originality or field-wide superiority claim follows from this extension.
