# Alloy task-family extension: matched Groq traceability ablation

**Status:** frozen before new inference; provider-compatibility amendments recorded below. **Date:** 2026-10-11. This is a cross-domain portability study on an existing benchmark, not a novelty claim: direct prior work already studies this task.

## Dataset

Use all 43 natural-language requirements over four Alloy models from the prepared CC BY 4.0 artifact by Cunha and Macedo (FM 2026). Each requirement has an oracle and a list of incorrect specifications. The expected generation target is three positive and three negative instance commands (258 total). Dataset/artifact hashes and attribution are in `ALLOY_LLM_TEST_CASE_DATASET_MANIFEST.md`.

## Conditions

Generate each requirement once per condition with Groq `openai/gpt-oss-20b`, temperature 0, fixed order, and the same Alloy model, prior-requirement descriptions, official `prompt_few.txt` context, schema described in the prompt, and count of 3 positive/3 negative cases:

1. **Basic+few-shot control:** asks for six Alloy commands and leaves the evidence field empty.
2. **ReqTest traceable+few-shot:** adds requirement-linked evidence quotations for each instance.

This is an output-format-matched ablation, not an exact reproduction of the paper's original unstructured response setup. No chain-of-thought is requested or retained. No repair calls, exclusions, manual edits, model training, or fine-tuning.

## Outcomes

Use the benchmark authors' AlloyTools JAR and analysis logic. The unmodified `analysis/analyze.py` crashed on zero-parse cases; the auditable copy `evaluation/analyze_alloy_robust.py` adds documented denominator and completeness guards only. Score parsing, satisfiability, consistency with prior requirements, consistency with the current oracle, completeness (all six cases valid), and detection of the full provided incorrect-specification set. Treat a generation error as zero valid instances and an incomplete requirement as not complete. A secondary custom report will compute requirement-paired, model-stratified bootstrap differences (10,000 resamples, seed 20261015). No superiority claim is made unless the paired interval excludes zero on a predeclared primary outcome and the method does not reduce valid-on-oracle rate. Even then, the finding would be limited to this Alloy task family and these two prompt conditions.

## Cost limit and commands

At freeze, project spend was **$6.967191075/$20** and GPT-OSS 20B cumulative spend was **$3.042071025**. Set a cumulative 20B model cap to **$3.792071025**, permitting at most $0.75 incremental spend across both arms; the shared project-wide $20 gate remains active. Stop on either gate.

Run each arm through the installed ReqTest client:

```powershell
reqtest alloy-generate data/cache/alloy-llm-testing/prepare/results/dataset.json --model openai/gpt-oss-20b --strategy basic --primer data/cache/alloy-llm-testing/prompt_few.txt --max-cost-usd 3.792071025 --max-completion-tokens 8192 --out results/alloy-formal-evaluation/basic.jsonl
reqtest alloy-generate data/cache/alloy-llm-testing/prepare/results/dataset.json --model openai/gpt-oss-20b --strategy traceable --primer data/cache/alloy-llm-testing/prompt_few.txt --max-cost-usd 3.792071025 --max-completion-tokens 8192 --out results/alloy-formal-evaluation/traceable.jsonl
```

Prepare official analysis inputs with `evaluation/prepare_alloy_scoring_inputs.py`; run the artifact analyzer separately for each condition with Java 17 and the provided AlloyTools JAR; then run `evaluation/analyze_alloy_comparison.py`. Keep raw responses, usage, complete-case logs, analyzer outputs, and paired analysis.

## Provider compatibility amendment (before the first complete benchmark run)

The initial attempt used Groq strict JSON Schema mode and produced repeated HTTP 400 `json_validate_failed` errors after one success. That incomplete attempt was stopped. Both conditions now use Groq JSON mode, with the identical schema retained in the prompt and enforced locally by ReqTest's validator. This changes only the provider response-format mechanism; requirements, prompts otherwise, model, sampling settings, order, scoring, budget cap, and outcome definitions are unchanged. The initial strict-schema attempt is retained under `pilots/`. A second JSON-mode attempt reached the full 43 requirements but had 18 provider validation failures, six incomplete arrays, and two malformed commands; it is retained as `pilots/basic-json-mode.jsonl`. Combined pilot spend is included in the Groq ledger. One-requirement smoke tests with response-format enforcement disabled have passed and failed intermittently, consistent with non-deterministic inference. The final full runs use the prompt schema and local validation only. Completion allowance was increased from 4,000 to 8,192 because several outputs hit the length limit.

## Scoring serialization amendment

Before formal scoring, inspection of the authors' analyzer output showed GPT-OSS sometimes returned Alloy commands with JSON-escaped `\\n` sequences represented literally instead of line breaks. The ReqTest output validator and scoring-input preparation now decode those separators even when the response mixes escaped separators and real line breaks. Raw JSONL is retained unchanged; no predicates, scopes, polarity labels, or expected solver results are altered. The previous scoring process was stopped before using its results. All per-condition analyzer inputs were regenerated from the saved raw outputs after this formatting-only change.

## Analyzer zero-denominator compatibility wrapper

The unmodified FM 2026 analyzer completed solver checks but crashed during report formatting when an arm produced zero syntactically valid instances for a requirement (`ZeroDivisionError` in `oracle/generated`). The original analyzer is preserved in the downloaded artifact. For completed score tables, `evaluation/analyze_alloy_robust.py` is a copy with only zero-denominator guards for requirement and aggregate validity percentages; parse, scope, prior-requirement, oracle, and erroneous-spec solver logic is unchanged. Both raw crash behavior and wrapper version/hash are retained for transparency.
The wrapper also corrects the artifact's completeness predicate for this application: the original equates `generated == valid` even when both are zero, labeling empty/error outputs complete. The wrapper requires exactly six generated commands and all six oracle-valid before marking a requirement complete; detection scores remain available only for complete requirements.

## Post-run traceability amendment (offline)

The initial scoring protocol compared evidence-blind basic output with traceable prompting, but the output-contract validator only required nonempty evidence. After both model-size arms completed, we audited saved evidence strings: 180/192 20B quotes and 230/258 120B quotes were case/whitespace-normalized verbatim substrings of their linked requirement. All requirement IDs matched. ReqTest's live validator now rejects traceable instances whose evidence is not present in the current requirement. This implementation change was made after inference; it was not used to filter the reported solver scores. The audit is lexical only and does not prove that an instance exercises the quoted behavior.
