# Qwen sensitivity scoring addendum

Date: 2026-10-12  
Study: post-hoc Qwen 3.8 27B sensitivity on RAITG v5  
Frozen generation protocol: [RAITG_QWEN38_SENSITIVITY_PROTOCOL.md](RAITG_QWEN38_SENSITIVITY_PROTOCOL.md)

## Scoring execution record

The first serial scoring attempt on the Windows-mounted checkout was stopped for runtime after 20 of 161 HTTPBin mutants. No partial result from that attempt was retained. A first Linux-local scoring pass was also discarded after audit found that the harness's absolute Windows SUT path could bypass the private mutant copy.

The final run corrected the harness path through `RAITG_SUT_PATH`. Each mutant ran in a private copy of the service source, with eight worker processes in parallel. The unchanged service baseline and each mutated service were tested with the same frozen, filtered test suite and official RAITG harness. Test validity was checked on the unchanged service before mutant scoring. The original SUT files were restored and their SHA-256 hashes verified against the frozen manifest after scoring.

The first completed analysis treated pytest exit code 5 as invalid for every generated file. An audit against RAITG v5's `scoring_v2/pipeline_v2.py` showed that its known-good rule accepts a module with active top-level code when it executes without error during collection, even if pytest collects no test functions. This affected Qwen and published RAITG artifacts. That first completed analysis and its mutant tables are preserved under `results/raitg-qwen38-sensitivity/superseded-v1/` and must not be cited as the current result.

The final run applies RAITG's active-script validity rule to all four arms. An unmutated-service failure is invalid and scores zero. Mutant timeouts count as killed; process errors remain separately reported. Mutant results are in `results/raitg-qwen38-sensitivity/mutants-*.csv`, the score summary is in `summary.json`, and requirement-level paired data and bootstrap comparisons are in `per-requirement-metrics.csv` and `analysis.json`.

The RAITG executable snippets were concatenated into one file per requirement. The original RAITG evaluation selected individual valid snippets. This all-or-nothing requirement rule can change relative performance and limits the interpretation of a superiority claim.

The scoring and analysis were offline. No additional LLM inference or Groq cost was incurred. The result is a post-hoc sensitivity analysis on two services from the same public RAITG v5 benchmark, not an independent replication or external holdout.
