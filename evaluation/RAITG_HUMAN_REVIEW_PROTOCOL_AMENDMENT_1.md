# Amendment 1: exploratory alignment of ratings and execution evidence

**Date:** 2026-10-11  
**Status:** Exploratory secondary analysis plan. The original frozen human-review protocol and its primary correctness outcome remain unchanged. This amendment was written before any independent human ratings were collected; it follows the automated judge pass and known execution outcomes, so it is not confirmatory.

## Question

Within the same 80-requirement, four-service sample, how strongly do blinded artifact correctness ratings associate with (a) whether the artifact passes on the original service and (b) its requirement-attributed named-mutant score?

## Measures and analysis

- Use the test-correctness score from each anonymous artifact. Average available reviewer scores per artifact before computing associations.
- Join by anonymous item ID to the private condition key, then by service and original requirement ID to the frozen 120B `per-requirement-metrics.csv`.
- Execution outcomes are `valid_on_original` and `requirement_mutant_score`. The latter is requirement-attributed named mutant kills divided by all listed mutants for the service.
- Report pooled Spearman rank correlation and a service-by-artifact-condition adjusted rank correlation, with percentile intervals from 10,000 bootstrap resamples of requirements within each service (seed 20261011). Resample paired candidate/baseline artifacts together.
- Also report mean perceived correctness by original-service pass/fail and by whether at least one named mutant was killed. These are descriptive contrasts only.

## Interpretation limits

The sample is post-hoc and drawn from four services in one benchmark release. Correlation does not validate either measure as a correctness oracle, establish causal relationships, or support generalization across projects or model seeds. The initial automated judge is a single Groq GPT-OSS 20B rating pass; its alignment analysis is explicitly not human evidence. If two independent human ratings are later provided, run the same analysis on that file and report inter-rater agreement separately. Do not pool human and automated ratings.
