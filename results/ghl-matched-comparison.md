# GHL-inspired matched Req2Test comparison

## Design

A single Groq GPT-OSS 120B run compared the GHL-inspired two-stage condition with saved traceable and BM25-RAG outputs on the exact same 200 Java and 200 PHP Req2Test holdout IDs (seed 29). The split and dataset SHA-256 are recorded in the JSON analysis and frozen protocol. The intermediate test-design list and both call usages are retained in each GHL output. This is an adapted reimplementation on individual requirement records, not a reproduction of Masuda et al.’s full-document GHL study.

## Per-language results

All values are means over 200 cases. Token F1 is lexical alignment to the provided reference test, not semantic correctness. `Evidence` is a lexical evidence-support proxy; structural validity does not establish test correctness.

| Language | Arm | Schema valid | Evidence | Reference token F1 | Cases | Latency (s) | Prompt tokens | Completion tokens | Inference cost ($) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| java | traceable | 1.000 | 0.195 | 0.204 | 1.28 | 4.31 | 755 | 1717 | 0.2287 |
| java | rag | 1.000 | 0.168 | 0.253 | 3.35 | 5.84 | 3141 | 2255 | 0.3648 |
| java | ghl | 1.000 | 0.175 | 0.210 | 3.67 | 8.15 | 1422 | 3050 | 0.4087 |
| php | traceable | 1.000 | 0.188 | 0.208 | 1.77 | 5.84 | 752 | 2242 | 0.2916 |
| php | rag | 0.996 | 0.173 | 0.300 | 3.58 | 6.22 | 3664 | 2357 | 0.3928 |
| php | ghl | 1.000 | 0.171 | 0.239 | 3.98 | 8.94 | 1415 | 3324 | 0.4413 |

## Equal-language paired differences

Difference is GHL-inspired minus comparator. The interval resamples cases within each language and gives Java and PHP equal weight. Intervals are descriptive, unadjusted for multiple metrics, and conditional on one generated run.

| Metric | vs traceable (mean [95% CI]) | Java | PHP | vs RAG (mean [95% CI]) | Java | PHP |
|---|---:|---:|---:|---:|---:|---:|
| reference_token_f1 | 0.0186 [0.0131, 0.0244] | 0.0064 | 0.0308 | -0.0519 [-0.0582, -0.0458] | -0.0425 | -0.0614 |
| evidence_support | -0.0190 [-0.0298, -0.0089] | -0.0205 | -0.0175 | 0.0023 [-0.0058, 0.0104] | 0.0065 | -0.0020 |
| schema_valid_rate | 0.0000 [0.0000, 0.0000] | 0.0000 | 0.0000 | 0.0020 [0.0000, 0.0060] | 0.0000 | 0.0040 |
| latency_seconds | 3.4697 [3.2101, 3.7207] | 3.8375 | 3.1019 | 2.5151 [2.2779, 2.7576] | 2.3148 | 2.7153 |
| prompt_tokens | 665.1900 [654.9850, 675.3525] | 667.0000 | 663.3800 | -1983.6425 [-2015.7700, -1951.7025] | -1718.8050 | -2248.4800 |
| completion_tokens | 1207.4500 [1097.6250, 1315.5000] | 1333.0200 | 1081.8800 | 880.6725 [778.0075, 981.9750] | 795.1400 | 966.2050 |

## Interpretation and limits

GHL-inspired generation increased reference-token F1 over traceable prompting by 0.0186 (95% paired bootstrap CI 0.0131 to 0.0244), but lowered lexical evidence support by 0.0190 and added 3.47 seconds average latency. It produced more listed test cases, which is not a coverage measure. Against RAG, it was lower on reference-token F1 by 0.0519 (95% CI −0.0582 to −0.0458) and slower by 2.52 seconds; schema validity was effectively tied. GHL used fewer prompt tokens than RAG but more completion tokens and slightly more inference spend in both languages. Thus this run does not show superiority over the strongest tested internal baseline (RAG); the traceable-only lexical gain comes with weaker evidence support and higher cost/latency.

The result is exploratory, uses one dataset and one Groq model/run, and tests an adaptation of GHL at requirement-record granularity. Req2Test reference tests are not a correctness oracle. No independent human ratings or service execution were included. It neither proves semantic test quality nor establishes originality. Masuda et al.’s high-level document method remains direct prior art; cross-paper scores are not comparable because its dataset, model, output type, and embedding metric differ.

## Artifacts and reproducibility

- Frozen protocol: `evaluation/GHL_MATCHED_REQ2TEST_PROTOCOL.md`.
- Reproducible analyzer: `evaluation/analyze_ghl_matched.py` (10,000 paired bootstrap replicates; seed 73).
- Machine-readable results: `results/ghl-matched-comparison.json`.
- Raw runs and per-case evaluation: `results/req2test-expanded-200-java/ghl.jsonl`, `ghl.evaluation.json`, and the corresponding PHP files.
- Source prior art: [Masuda et al. (2025)](https://arxiv.org/abs/2510.03641).
