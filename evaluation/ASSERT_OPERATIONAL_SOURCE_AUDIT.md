# ASSERT operational source audit

Updated 2026-10-12. This is a bounded source inspection of ASSERT, not a full reproduction or feature comparison. Repository: [responsibleai/ASSERT](https://github.com/responsibleai/ASSERT), inspected commit [`49848007ee2d4e208a5cf53a046f4ef164860720`](https://github.com/responsibleai/ASSERT/tree/49848007ee2d4e208a5cf53a046f4ef164860720). The checkout is cached at `data/cache/assert-audit/` and ignored by Git.

## Direct scope overlap

ASSERT describes a requirement-driven harness for AI agents and LLM applications. Its pipeline derives behavior categories from natural-language specifications, generates single-turn and multi-turn cases, runs them against targets, and judges conversations against the specified policies. This is direct overlap with ReqTest's broad specification/requirement-conditioned test-generation and evaluation framing, although ASSERT's primary target is AI application behavior while ReqTest also targets conventional API/service tests.

## Recovery behavior

At the inspected commit, `assert_ai/stages/inference.py` loads completed `test_case_id` values from the existing `inference_set.jsonl` (unless the stage is explicitly forced or the stored configuration fingerprint differs), excludes those cases from `pending_test_cases`, and appends each completed inference row as asynchronous tasks finish. `assert_ai/core/io.py::append_jsonl_row` flushes and calls `os.fsync` after each row. This implements resumable, durable per-case inference output. The source therefore directly demonstrates the same core checkpoint-and-resume behavior measured for ReqTest, and goes beyond the Q-REST-at recovery baseline on durability semantics. We did not run an ASSERT outage experiment; this conclusion is source-level.

Relevant pinned sources and SHA-256:

| File | SHA-256 |
|---|---|
| `assert_ai/stages/inference.py` | `faee1307f6d9282f24d808f1410f7e699948af65dff83626e165d29bf9a0f9a2` |
| `assert_ai/core/io.py` | `5c1236796156ee9b15a489e6ad209c2f6f1a0ea1df725320a472797c2cc95036` |
| `pyproject.toml` | `b284fda491b0dd1f0b94fba657ddfd968c15566db1508a801e0495f3330aa922` |

## Packaging and limits

The pinned `pyproject.toml` declares 11 direct runtime dependencies and Python >=3.11. ReqTest currently declares no required runtime dependencies for its core wheel. This is a metadata comparison only: it does not measure install time, transitive footprint, or equivalent functionality, and ASSERT includes provider integrations and trace-aware evaluation not represented by ReqTest's core install.

ASSERT has substantial token accounting: `assert-ai estimate` estimates token usage without provider calls, and `runner.run_pipeline` attempts an advisory token estimate before execution. If estimation fails, the runner logs a warning and continues. The inspected estimator/runner has no dollar price table, cumulative USD reservation, or hard spend cap. Token estimation is a useful usage-planning feature, but it does not enforce a monetary ceiling. This source search is specific to the pinned checkout and does not prove that no future or optional integration can impose provider-side limits.

## Resume-identity coverage (2026-10-12)

The inference fingerprint hashes the complete test-set file content, so a changed requirement/test case invalidates the cached inference artifact. This is stronger than trusting only a completed `test_case_id`, and means stale outputs are not reused after test-set edits. A source-executed micro-experiment identified a narrower omission: with test-set bytes and model identifier held fixed, changing `target.model.temperature` and `target.system_prompt` left the fingerprint unchanged. The pinned resume branch then trusts the stored hash, loads completed IDs, and skips those rows. The inference source uses those target settings at runtime. ReqTest's benchmark resume metadata records temperature, and its validator rejected the corresponding change. This is only one resume-field comparison, not evidence of overall resume superiority; ReqTest does not currently fingerprint prompt-code revisions or every inference parameter either. See [`ASSERT_REQTEST_RESUME_IDENTITY_PROTOCOL.md`](ASSERT_REQTEST_RESUME_IDENTITY_PROTOCOL.md) and the [result](../results/assert-reqtest-resume-identity/REPORT.md).

## Claim consequence

The source-level recovery comparison against Q-REST-at remains valid for that pinned artifact, but durable per-case recovery is not distinctive against ASSERT. ASSERT's full test-set hash is robust to content changes; one experiment found its fingerprint omits target sampling temperature and target system prompt, while ReqTest rejects a changed benchmark generation temperature. This is a bounded identity-coverage difference, not an end-to-end product advantage. ASSERT estimates token usage, but the inspected run path treats this as advisory and has no source-visible monetary cap; ReqTest's reservation/cap workflow remains an operational distinction for these pinned versions. Coupled with the direct requirements-to-executable-evaluation overlap, this audit rules out presenting resumability or natural-language specification input as novel capabilities on their own. Originality and superiority remain unproven pending broader comparisons and user/outcome evidence. See [`SOFTWARE_CLAIM_AUDIT.md`](SOFTWARE_CLAIM_AUDIT.md) and [`ORIGINALITY_ASSESSMENT.md`](ORIGINALITY_ASSESSMENT.md).
