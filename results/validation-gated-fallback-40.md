# ReqTest validation-gated fallback: exploratory 40-case analysis

The recorded rule selects traceable when it passes the unmutated implementation, otherwise selects contract when it passes; mutant outcomes never determine selection. Since this rule was recorded after existing artifacts were available, the result is post-hoc and exploratory.

Selected traceable for 37/40 requirements, contract fallback for 1, and neither for 2. Valid-suite rate: 95.0%.

Requirement-equal-weighted mutant-kill rate: 92.5%; pooled mutants killed: 84/91 (92.3%).
Paired difference from traceable alone: +2.5%; requirement bootstrap 95% CI [+0.0%, +7.5%] (10000 resamples, seed 20261012).

This analysis reuses outcomes from the existing RESTestBench census. It adds no inference and does not establish confirmatory superiority or originality; the combined rule needs a new held-out evaluation and a direct comparison with execution-feedback/repair baselines.

The selection rule is in `evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md`; per-requirement results and input hashes are in `validation-gated-fallback-40.json`.
