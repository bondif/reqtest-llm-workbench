# ASSERT–ReqTest resume identity check

Date: 2026-10-12. This source-level micro-experiment tests whether one inference-affecting setting is included in each tool's resume identity. It is not a generated-output quality evaluation.

## Question and fixed comparison

Hold the test-set bytes, test-case ID, target model name, token limits, and evaluator config constant. Make two separate changes: change target model sampling temperature from 0.0 to 0.7 with the system prompt held fixed; then change only the target system prompt with temperature held fixed. Does the pinned ASSERT inference fingerprint change, and does ReqTest's benchmark resume validator accept the changed temperature?

The candidate stale-reuse condition is concrete: ASSERT's prompt stage reads the target model's temperature and target system prompt, while `_inference_config_fingerprint` is used to decide whether completed `test_case_id` rows can be reused. If those changes do not affect the hash, the normal resume branch regards prior completions as compatible.

## Procedure and artifacts

`evaluation/run_assert_reqtest_resume_identity.py` verifies ASSERT commit `49848007ee2d4e208a5cf53a046f4ef164860720` and the SHA-256 of `assert_ai/stages/inference.py`. It dynamically executes that exact source's `_inference_config_fingerprint` AST function in the two one-variable comparisons, and asserts the pinned `run_inference` resume branch loads completed IDs when the stored config hash matches. It then calls ReqTest's current `_validate_resume_metadata` with otherwise identical benchmark metadata where only `temperature` differs. No provider inference is performed. Machine output: `results/assert-reqtest-resume-identity/analysis.json`.

## Outcome

The ASSERT fingerprint stayed unchanged in each one-variable comparison; the pinned resume source loads prior completed IDs and filters them from pending cases when the hash matches. ReqTest rejects the counterpart benchmark resume because `temperature` is a required resume field. The changed target settings are runtime inputs in ASSERT's inference implementation, so this is a potential stale-output reuse path for that pinned version.

## Limits

This is one fingerprint-dimension comparison, not a full ASSERT pipeline run or a matched execution of both products. ASSERT does hash the complete test-set content and discards the artifact if that hash changes; this is stronger coverage than merely keying checkpoints by ID. ReqTest includes the benchmark sampling temperature but does not hash the prompt implementation, provider service, or every runtime detail in its resume metadata. The results do not establish that either system's whole resume policy is superior, do not establish user prevalence or quality impact, and do not establish field-wide uniqueness. See [`ASSERT_OPERATIONAL_SOURCE_AUDIT.md`](ASSERT_OPERATIONAL_SOURCE_AUDIT.md) and [`SOFTWARE_CLAIM_AUDIT.md`](SOFTWARE_CLAIM_AUDIT.md).
