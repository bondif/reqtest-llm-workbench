# Exploratory ReqTest sampling replication: RestTSLLM category slice

## Status and purpose

This protocol was frozen on 2026-10-12 before the five new inference calls. It extends, but does not replace, the already reported single ReqTest generation. The previous comparison was one sample and post-hoc; this small sampling replication estimates whether its score is sensitive to output sampling. It is exploratory and not a preregistered confirmatory study.

## Fixed task and generation conditions

- Five independent ReqTest `contract` generations for the exact same requirement: “For the Categories API: creating a category with a non-empty name of at most 30 characters succeeds and returns its positive identifier and exact name. Empty names and names longer than 30 characters are rejected with 400. A category created through POST can be retrieved through GET, updated through PUT using its created identifier, and deleted through DELETE; the updated name is returned and the deleted category is absent from the list. Use unique test data and do not assume any identifier exists.”
- Provider/model: Groq `openai/gpt-oss-20b`; temperature 0.2; 4,096 maximum completion tokens; runtime OpenAPI discovery disabled; cached public OpenAPI only. No RAG, chain-of-thought strategy, fine-tuning, or training.
- The adapter's new `REQTEST_TEMPERATURE` setting controls initial generation and one permitted static/source repair. The default remains 0.0. A generation needing a static repair is retained with its repair count; no test is repaired after reference execution or mutant execution.
- Model-ledger cap is unchanged at $4.10; the project ledger enforces the hard $20 cap. The five planned initial requests plus any static repair requests must all be refused before transport if either cap would be exceeded. No cap or alert is raised to fit the experiment.
- Each final generated file is saved without manual edits along with the captured inference output(s), static audit, source hash, temperature, call count, and actual cost.

## Frozen evaluation

1. Run Python syntax and the ReqTest static contract/source audit. Invalid generations remain in the denominator of five and are reported as generation failures.
2. Run each usable file once against the unchanged reference API through the checked-in .NET bridge. If it fails, mark that sample reference-invalid and do not repair it or mutation-score it.
3. Run Stryker.NET 5.0.0 with `Advanced`, `disable-mix-mutants=true`, `additional-timeout=5000`, mutating only `**/Services/CategoryService.cs`. Preserve the fixed 20-mutant denominator (12 block-overlap mutants excluded; uncovered eligible mutants count as not killed).
4. Report generation-valid and reference-valid counts, each sample's kills/20 and cost, median and range among reference-valid runs, and all six previously measured RestTSLLM model-suite scores. No p-value will be used: five generated runs and 20 correlated fixed mutants do not support a broad inferential claim.

## Interpretation limits

The prompt, manually selected single API requirement, API, and mutant set remain narrow. Temperature replication does not address prompt/input mismatch with RestTSLLM, cross-API transfer, user utility, or the prior-art originality question. Even a consistent positive difference would support only a bounded descriptive result on this target; it cannot prove global superiority or algorithmic originality.
