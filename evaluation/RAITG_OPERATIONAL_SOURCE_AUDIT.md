# RAITG operational source audit

Updated 2026-10-12. Inspected the cached public RAITG repository [TestCaseGen_Research](https://github.com/javvadivijayprasad/TestCaseGen_Research/tree/aede3cdff9f1050b428610fa3f4ee82c4870c709) at commit `aede3cdff9f1050b428610fa3f4ee82c4870c709` (v5.0.0). This is a source inspection of its main experiment runner and adapter; it is not a full install-time or fault-injection comparison. No inference was made.

## What the pinned source implements

`scripts/run_experiment.py` writes one JSON file per condition and requirement after generation, deterministic verification/repair, and mutation scoring. By default it resumes: if that file exists and parses with the fields it uses, it reuses the record and skips inference; a corrupt/unreadable file is rerun. `--no-resume` disables this. Thus RAITG already has per-requirement checkpointing and avoids replaying completed requirements.

The checkpoint identity is comparatively permissive in the inspected implementation: the file name is condition plus requirement ID. On resume it does not visibly compare the saved requirement text, dataset hash, prompt version, model/backend, temperature, source snapshot, or mutation harness before reusing the record. The runner overwrites each checkpoint using `Path.write_text` and does not fsync or atomically replace the per-case file. These are source observations, not evidence that a corrupted/stale checkpoint occurred in the published runs.

The LLM adapters implement retries for selected transient API errors. The README estimates aggregate input/output token use and a rough provider price, and each saved run record contains token telemetry. The inspected run path does not implement a cumulative USD preflight reservation or hard project cost cap. Token/cost estimates in documentation are not spend enforcement.

## Comparison to ReqTest, and limits

The public scores already show RAITG is a direct executable API-testing comparator: ReqTest does not beat RAITG's published source-grounded artifacts on the frozen 120B four-service execution evaluation. This source audit confirms RAITG already supports basic per-requirement resume, so resumption itself is not a ReqTest-only capability. A deterministic one-case test then changed only the requirement statement while retaining ID/condition: RAITG reused the old result without calling the stub generator, whereas ReqTest's checkpoint content validator rejected the stale row. This demonstrates a checkpoint-identity difference for these exact implementations, but not user prevalence or a quality outcome. ReqTest's narrower operational differences in the inspected versions are stricter resume metadata/content validation and a guarded cumulative dollar cap. These differences are not yet established as unique against the whole field. The procedure and outputs are in [`RESUME_IDENTITY_COMPARISON_PROTOCOL.md`](RESUME_IDENTITY_COMPARISON_PROTOCOL.md) and [`../results/resume-identity-comparison/REPORT.md`](../results/resume-identity-comparison/REPORT.md).

Relevant source hashes (SHA-256):

| File | SHA-256 |
|---|---|
| `scripts/run_experiment.py` | `564f44d2a12088645ab0af0a338cb955200d80394904b71b8d9622d6bbd4d8ab` |
| `scripts/llm_adapter.py` | `3b3368ddceaaa30c4fc4f01e815de43f54dcc873506ea72aefa90ca20c9b8c3d` |
| `README.md` | `f24f4cdf33f0c974554560089e601a9a5836047761887ad94141c9314571adce` |

## Claim consequence

RAITG is prior art for requirements-grounded executable test generation, verification, repair, mutation evaluation, and per-case resume. ReqTest's strict checkpoint validation and cumulative USD cap are concrete software characteristics worth testing, but not a basis for claiming superiority or originality without matched operational outcomes and a broader tool audit. The measured test-quality comparison currently favors RAITG's published source-grounded artifact. See [`SOFTWARE_CLAIM_AUDIT.md`](SOFTWARE_CLAIM_AUDIT.md) and [`ORIGINALITY_ASSESSMENT.md`](ORIGINALITY_ASSESSMENT.md).
