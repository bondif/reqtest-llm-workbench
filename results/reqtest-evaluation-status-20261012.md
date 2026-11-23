# ReqTest evaluation status (2026-10-12)

This is an internal evaluation status note, not a manuscript.

## What the completed benchmark supports

The completed post-hoc RAITG v5 comparison covers 172 requirements across four services. ReqTest traceable had 34.0% service-equal validity and 0.0194 mean requirement-level mutation adequacy. Published RAITG full-context artifacts had 41.7% validity and 0.0314 adequacy. The paired traceable-minus-published-full mutation difference was -0.0120 (95% percentile bootstrap CI -0.0356 to 0.0067); the validity difference was -7.6 percentage points (CI -15.5 to +0.4 points). This does not establish superiority over the strongest published reference arm.

Against the newly generated RAITG prompts on Groq GPT-OSS 20B, ReqTest traceable scored higher: mutation difference +0.0189 (CI +0.0132 to +0.0247) and validity difference +32.8 points (CI +26.8 to +38.9). The generated RAITG arms had only 1.25% validity across this study. This is a matched implementation comparison, not a clean comparison to the best published results, and should not carry a broad superiority claim.

The result therefore supports a useful performance contrast under one benchmark protocol, but it does not establish originality. The related-work audit has already identified substantial overlap with RESTest, RAITG, and requirement-traceability approaches. The benchmark is public and post-hoc; it is not an independent holdout. The human review packet remains unrated because reviewers are unavailable.

## Qwen sensitivity run status

The frozen Qwen 3.8 27B sensitivity protocol targeted 92 public requirements across httpbin and Flaskr, comparing ReqTest traceable with RAITG requirement-only under identical model settings. It generated 36 ReqTest/httpbin cases, then encountered two Groq HTTP 503 over-capacity responses and a transport failure without an HTTP status. Inference was stopped. Three cost reservations remain pending because those outcomes are uncertain. No paired scoring was run; the treatment arms and services are incomplete.

At interruption, recorded project spend was $11.3495886 and retained pending reservations totaled $0.02732. The project hard cap remains $20; conservative remaining headroom is $8.6230914. Do not resume Qwen inference until those reservations are reconciled and provider capacity is available.

## Software and reproducibility checks

The local software test suite passes: 112 tests. The evaluation runner now resolves model-specific ledgers correctly and stops after an uncertain inference outcome. The frozen Qwen protocol, exact preflight, raw per-case generation audit, and interruption status are saved with the experiment artifacts.

## Decision

ReqTest is functional and has reproducible evaluation artifacts, but the requested claim that it demonstrates originality compared with existing research is not supported yet. The strongest completed comparison does not outperform published RAITG full-context results, the attempted cross-model sensitivity study is incomplete, and no independent human review is available. Keep claims limited to the measured benchmark and feature differences until a genuinely distinct contribution and independent evaluation are established.
