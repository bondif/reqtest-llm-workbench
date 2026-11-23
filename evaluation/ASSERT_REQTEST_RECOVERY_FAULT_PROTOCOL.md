# Matched ASSERT–ReqTest recovery fault injection

Status: frozen before matched execution. Date: 2026-10-12. No provider API calls are permitted in this experiment.

## Question

With the same four prompt items, a single failure on inference call 3, and serial per-item processing, how many successful completions are persisted, replayed, and recovered by the pinned ASSERT inference stage and the ReqTest benchmark CLI?

This evaluates interruption recovery only. It is not a comparison of model quality, test correctness, latency, billing, or overall software superiority.

## Pinned implementation and fixture

- ASSERT: `responsibleai/ASSERT` commit `49848007ee2d4e208a5cf53a046f4ef164860720`, cached under `data/cache/assert-audit/`. The run must verify the pinned `assert_ai/stages/inference.py` SHA-256 before importing or executing it.
- ReqTest: current workspace package. The run records the implementation fingerprint exposed by the benchmark CLI.
- The exact four shared requirement texts are `Requirement Q01: The system shall complete action 1.`, `Requirement Q02: The system shall complete action 2.`, `Requirement Q03: The system shall complete action 3.`, and `Requirement Q04: The system shall complete action 4.` ReqTest benchmark seed 524 places all four in its 20% holdout; one extra train-only filler row ensures a nonempty training partition. The shared item order is Q01–Q04. ASSERT's prompt descriptions equal these requirement texts byte-for-byte. ReqTest metadata must verify the resulting holdout contains exactly these four IDs in this order before interpreting the injected-failure results.
- Each tool runs serially, one generation call per item, temperature zero. ASSERT's error-fail ratio is fixed at 0.30 before execution so one failed item (25%) is retained as a per-row failure and can be retried on resume.
- A deterministic in-process replacement for the provider generation function returns a synthetic completion for calls 1, 2, 4, and 5, and raises one synthetic `LLMProviderError` / HTTP 503-equivalent on call 3. There is no outbound network access in the ASSERT arm; the ReqTest arm calls a local loopback HTTP stub only.
- No LLM API, training, or model weights are used. Synthetic success responses are counted as completion units, not provider latency or cost.

## Procedure

1. Verify the ReqTest partition is precisely Q01–Q04 in order. Run its actual `benchmark` CLI with a local OpenAI-compatible stub. Fail the third request once. Preserve and count the incomplete output, then invoke the unchanged CLI with `--resume` and count new calls, duplicate successful completions, and final unique outputs.
2. Invoke pinned ASSERT `run_inference` with the same four requirement descriptions/order and patch only provider-bound `session.generate` with the identical success/failure schedule. Fail call 3 once; let ASSERT's normal row writer run. Reinvoke the unchanged stage against the same test set/output directory and count cached rows, new calls, replay, and recovered outputs.
3. Hash the protocol, pinned ASSERT source, ReqTest implementation, and exact four-item input. Do not alter a comparator implementation or adjust the failure threshold after observing results.

## Outcomes

Report per tool: initial requests including the injected failure; successful completions before/after resume; rows durably persisted at interruption; resumed/skipped cases; duplicated successful completions; final unique outputs; source/config/input hashes; and whether the stage/CLI reports completion.

## Interpretation limits

The injection is at the model-client boundary in ASSERT and at the local HTTP boundary in ReqTest. These are corresponding inference-call boundaries but not identical transport stacks. The same four items and call order make the work units comparable; response schemas differ because the software tasks differ. The local fake provider cannot establish real provider billing, network failure frequency, filesystem durability after power loss, or user-visible impact. A tie would show recovery parity for this scenario, not general parity across all interruption points. No conclusion about test quality or novelty follows.
