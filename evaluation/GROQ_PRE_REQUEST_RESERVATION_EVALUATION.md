# Groq pre-request reservation failure-path evaluation

Date: 2026-10-12. Purpose: verify that ReqTest's project-level $20 ceiling cannot be reused after a request was sent but provider usage is missing from the response. This is a local fault-injection test, not a live provider experiment.

## Frozen scenario and outcome

The test uses GPT-OSS 20B's configured input/output prices, a 100-byte prompt, a 10-token completion maximum, and a project cap exactly equal to the calculated request reserve ($0.0000105). A stub returns a completion without token-usage metadata, modeling an ambiguous/unpriced provider response. ReqTest records a pending reservation before the stub is called. After the missing-usage error, a second client reloads that reservation and refuses a second request before transport. The stub is reached once; the project ledger contains the pending reservation. A separate successful mocked call verifies that provider-reported usage settles the reservation and clears the pending list.

The executable check is `tests/test_project_budget.py::test_unknown_usage_keeps_durable_reservation_and_blocks_reuse`; the settlement assertion is in `tests/test_generation_schema.py::test_groq_qwen38_pricing_reasoning_control_and_budget_ledger`. These tests use temporary ledgers and mocked responses; they make no Groq calls and cannot change the project's spend.

## Change evaluated

Before this fix, ReqTest checked a worst-case reservation before sending but persisted only provider-reported cost afterward. If a completed inference returned no usage or the connection failed ambiguously, the next run could see the call as free. ReqTest now writes and fsyncs an atomic pending reservation in the shared project ledger before transport while holding the cross-process budget lock. Success replaces the pending reservation with actual reported cost. Missing usage, transport uncertainty, or a crash leaves the reservation counted against available project and model budget. The `reqtest budget status` command exposes pending reservations; `reqtest budget reconcile ID --actual-cost-usd VALUE --note "..."` lets an operator resolve one after checking provider-side usage. This deliberately favors avoiding a cap overrun over recovering apparent headroom automatically.

## Prior-art boundary

The inspected ASSERT revision describes token estimation as advisory and has no inspected cumulative USD guard; the inspected RAITG revision records token telemetry and rough cost estimates but no inspected hard USD preflight cap; the inspected RESTifAI revision reports run cost after generation without an inspected cumulative preflight cap. See the pinned source audits: [`ASSERT_OPERATIONAL_SOURCE_AUDIT.md`](ASSERT_OPERATIONAL_SOURCE_AUDIT.md), [`RAITG_OPERATIONAL_SOURCE_AUDIT.md`](RAITG_OPERATIONAL_SOURCE_AUDIT.md), and [`RESTIFAI_OVERLAP_AUDIT.md`](RESTIFAI_OVERLAP_AUDIT.md). A current public product, [noburn](https://noburn.dev/), also documents preflight project, per-user, and per-run LLM spend limits. ReqTest's local durable reservation design has not been compared head-to-head against it. Therefore, hard spend caps are not unique as a general software feature; the supported distinction is limited to the inspected academic tools above, and this mechanism does not establish generated-test quality or method originality.

## Verification and spend

`python -m pytest tests -q` passed **92 tests** after the change. The rebuilt 57,970-byte wheel (SHA-256 `9ea3bf44c8a1ec4d7675c3ce569cea6400b4c2534afb864bc02e80ca2c0edce5`) passed isolated installation, CLI startup, budget status/reconciliation, implementation-fingerprint validation, a 200-record offline scoring run, and the mocked missing-usage reservation check; see [`package-smoke-20261012-v5/REPORT.md`](../results/package-smoke-20261012-v5/REPORT.md). The authoritative ledger remained **$11.032367025 / $20.00**, leaving **$8.967632975**. No API inference was used. The user said they would adjust the Groq alert; this implementation retains the $20 software-side ceiling and does not change account alerts.
