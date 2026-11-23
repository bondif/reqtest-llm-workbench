# Independent GPT-OSS 120B generation repeat: RAITG Task Manager

**Frozen:** 2026-10-11 before inference. **Purpose:** estimate within-model generation variability on the fixed RAITG Task Manager case set. This is a same-corpus stochastic replication, not independent-service generalization.

## Protocol

Use the existing RAITG v5 FastAPI Task Manager snapshot (40 requirements, 54 frozen mutants) and the already pinned scorer. Generate the four arms defined in `evaluation/run_raitg_reqtest_comparison.py`: RAITG requirement-only, RAITG source-grounded, ReqTest traceable, and ReqTest OpenAPI-contract. Model is Groq `openai/gpt-oss-120b`, temperature 0, one generation and the script-prescribed RAITG verification/repair behavior. Rescore both fixed published RAITG artifacts as comparators. No prompt edits, manual repair, exclusions, or mutation-informed generation. Results go to a fresh directory and remain separate from both previous runs.

Primary outcome: requirement-level all-54-mutant kill score with invalid-on-original tests assigned zero. Also report valid-on-original rate, paired bootstrap intervals, wins/ties/losses, generation cost, and scorer timeouts/setup failures. Compare each ReqTest arm to the same-run RAITG source-grounded arm and fixed published source-grounded artifacts. Treat cross-seed aggregation as repeated measurements on one task set, not added independent requirements.

## Cost ceiling

At freeze, shared project ledger: **$6.667110825/$20**; 120B model ledger: **$3.40188765**. Permit at most **$0.75 incremental 120B spend**, with the client's project-wide $20 hard cap still active. Stop when the model-specific extension cap is reached. Inference uses only `GROQ_API_KEY`; no training or fine-tuning.

## Reproduction

Set `REQTEST_RAITG_RESULT_DIR=results/raitg-task-manager-120b-repeat2`, `REQTEST_RAITG_MODEL=openai/gpt-oss-120b`, and `REQTEST_RAITG_EXTENSION_CAP_USD=0.75`; run `python evaluation/run_raitg_reqtest_comparison.py generate`, then `score`, then `python evaluation/analyze_raitg_reqtest_comparison.py` with the result path and bootstrap seed 20261012. Preserve incomplete arms and report them as such.
