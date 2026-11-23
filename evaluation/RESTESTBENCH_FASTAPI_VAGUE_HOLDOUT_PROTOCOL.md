# RESTestBench FastAPI vague-wording holdout (22 cases)

Status: frozen before inference; exploratory generalization evaluation.

## Question and limits

On 22 RESTestBench FastAPI requirements whose vague wording had not appeared in prior saved runs, does ordered portfolio selection among ReqTest traceable, ReqTest contract, and an APITestGenie-public-prompt-derived adapter improve reference-validity and mutation-score relative to each candidate alone? The 22 are selected by a reproducible data-coverage rule, not outcome: the full 63-case dataset minus every ID in an existing saved `use_precise=false` FastAPI run. Their precise wording has prior exposure, so this is a **new wording-condition holdout**, not a held-out set of requirement intents. One service and one generation per arm make this exploratory.

## Frozen data and conditions

`freeze.json` records the exact 22 IDs, requirement/vague/precise/golden-test hashes, mutant counts, benchmark commit and runner/source hashes. Primary metric is requirement-equal-weighted mutation kill fraction, invalid reference tests contribute zero; secondary outcomes are reference pass rate, conditional kill rate, and cost/latency. Paired bootstrap uses 10,000 case resamples, seed 20261012. Conditions use Groq `openai/gpt-oss-20b`, temperature zero, no RAG and no CoT, and the pinned official RESTestBench generate/execute/evaluate path on the documented WSL host-run service. APITestGenie condition is a public-prompt adaptation to pytest, not the full system.

Portfolio selection uses the order traceable → contract → APITestGenie-derived prompt and selects the first generated suite that passes the unmutated reference service. Mutant results are not consulted. If none passes, the first candidate is retained. All arms run sequentially because they share the FastAPI service and database. The golden tests are run as a separate reference condition. No user study or model judge is used.

## Spend and reporting

The shared project ledger is authoritative and enforces the user's unchanged $20 ceiling. This evaluation additionally stops after $0.50 of incremental GPT-OSS 20B spend; the per-model absolute cap is set from the existing model ledger plus $0.50. Costs are serialized through the project's existing budget guard. No alert settings are changed. Stop on any ledger warning, ambiguous reservation, service integrity failure, or incomplete generated/executed artifacts. Do not retry an inference failure silently.

This protocol and `freeze.json` are exploratory; prior precise-form outputs are known. Report all per-case outcomes, generation failures in the denominator, paired intervals, chosen-source lineage, and all deviations. A positive result would support only this selector on this wording slice; it cannot prove field-wide superiority or algorithmic originality.

## Completed exploratory wording-holdout results (2026-10-12)

The frozen 22-case run used the complement of seven saved prior vague-condition configurations; the coverage audit is `results/restestbench-fastapi-vague-holdout-22/coverage_audit.json`. The vague texts were new to the evaluated condition, but all 22 requirement intents had appeared in precise form. Traceable/contract/APITestGenie-prompt adaptation reference pass counts were all 15/22, with pooled mutant kills 26/47, 23/47, and 25/47. The reference-gated portfolio (traceable → contract → prompt adaptation) selected 15, 2, and 0 suites, with 5 no-valid-candidate placeholders; its official replay passed 17/22 and killed 28/47. The golden condition passed 22/22 and killed 47/47.

Primary requirement-equal-weighted portfolio-minus-traceable difference was +3.03 percentage points (paired percentile bootstrap 95% interval [0.00, +9.09]); portfolio-minus-prompt-adaptation was +5.30 ([0.00, +11.36]); portfolio-minus-contract was +11.36 ([+3.03, +22.73]). Conditional mutant kills among reference-passing suites were 82.4% for the portfolio versus 89.7% for traceable. Thus selection recovered two reference-valid suites in this small slice, but reliable mutant-score improvement is not demonstrated. All five run checkers and source/outcome lineage audits passed. Actual inference spend was $0.068063775; project spend is $11.2418856/$20, with no pending reservations. Read [`../results/restestbench-fastapi-vague-holdout-22/REPORT.md`](../results/restestbench-fastapi-vague-holdout-22/REPORT.md) and [`../results/restestbench-fastapi-vague-holdout-22/analysis.json`](../results/restestbench-fastapi-vague-holdout-22/analysis.json). This result does not establish field-wide superiority, independent-intent generalization, or algorithmic originality.
