# Cross-model repeat: RAITG Task Manager

**Status:** frozen before inference. **Date:** 2026-10-11. Exploratory same-corpus comparison; not an independent dataset.

## Question

Does ReqTest's result on the fixed RAITG Task Manager corpus change when the Groq model changes from GPT-OSS 20B to GPT-OSS 120B? This is a robustness check of model dependence, not an estimate of generalization to other services.

## Design

Use all 40 requirements and all 54 frozen mutants from the already hash-verified RAITG v5 FastAPI Task Manager snapshot. Generate four arms: official RAITG requirement-only with its published verifier/one repair; official RAITG source-grounded with the same; ReqTest traceable; and ReqTest OpenAPI contract. Use Groq `openai/gpt-oss-120b`, temperature zero, the same prompt versions, one initial generation and at most one prescribed repair, the same pinned environment and scorer. No prompt tuning, exclusions, source edits, or manual repairs. Re-score the fixed published RAITG requirement-only and source-grounded artifacts as external references. Keep this run in its own results directory; do not pool its generated tests with earlier generations as independent observations.

Primary descriptive outcome: mean requirement-level all-54-mutant kill rate, with invalid-on-original tests contributing zero. Also report valid-on-original rate, paired requirement bootstrap 95% intervals (10,000 resamples, seed 20261011), win/tie/loss counts, and generation cost. A positive paired interval is not evidence of cross-service superiority because this is one previously used application and a post-hoc fixed reference. Interpret any difference between 20B and 120B as model sensitivity only.

## Spend limit

At protocol freeze, total project spend was $6.367016625 of $20; the GPT-OSS 120B ledger was $3.10179345. This run has an incremental model-ledger cap of $0.75, and the shared project-wide cost gate remains $20. All requests must use the installed Groq budget gate and `GROQ_API_KEY`; no other model provider, training, or fine-tuning is permitted. Stop before any request that would cross either limit.

## Commands and outputs

Run `evaluation/run_raitg_reqtest_comparison.py generate` with `REQTEST_RAITG_RESULT_DIR=results/raitg-task-manager-120b` and `REQTEST_RAITG_MODEL=openai/gpt-oss-120b`. Set `REQTEST_RAITG_EXTENSION_CAP_USD=0.75`. Then run `score` with the same results path and pinned study dependencies, followed by `evaluation/analyze_raitg_reqtest_comparison.py` with bootstrap seed 20261011. The sample manifest, raw responses, generated tests, execution logs, scores, analysis, and cumulative model/project ledgers are retained. If any generation arm is incomplete, label it incomplete and do not make a full-arm comparison.
