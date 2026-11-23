# Q-REST-at HealthWatcher third-corpus prompt comparison

Frozen before Groq inference. This extends the matched prompt-package comparison to a third dataset in the pinned Q-REST-at repository, with the corresponding published full-precision PT6 model predictions. It is a dataset replication, not a novel ReqTest method.

## Data and comparator

- Repository: `Q-REST-at/Q-REST-at`, commit `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`.
- Inputs: all ten official samples under `data/HealthWatcher/{01..10}`, with RE.csv, associated ST.csv, and mapping.csv.
- Comparator: corresponding `MIS_NONE_HW` full-precision Mistral PT6 outputs under `out/RQ1_RQ2_full_PT6/out/MIS_NONE_HW/2025-05-24/00_18_27/{01..10}/res.json`.
- Before inference, validate all requirement/test IDs, mappings, output IDs, counts, and hashes. If a mismatch is found, do not infer until a dated protocol amendment is added.
- Keep the input data and results in ignored `data/cache/`; the data's separate upstream license/provenance is unverified, so do not redistribute it.

## Inference

- Arms: exact pinned Q-REST-at DEFAULT and PT6 prompt templates, identical serializer, data, and model settings.
- Model: Groq `openai/gpt-oss-20b`; temperature 0.1; reasoning effort low; 512 maximum completion tokens; no RAG and no chain-of-thought collection.
- One run per prompt arm, on all requirements from the ten sample folders.
- Incremental allowance $0.25 per arm; shared project cap $20.

## Analysis

Primary: DEFAULT-minus-PT6 equal-sample mean binary link F1, with a paired sample-folder bootstrap. Report pooled F1/precision/recall, unknown IDs, output validity, candidate-pair count, exact-set agreement, Jaccard, latency, and cost; compare both model arms descriptively against pinned Mistral PT6.

Because earlier Q-REST datasets repeat requirement IDs across folders, also report the post-hoc two-way bootstrap from `QREST_TRACE_LINK_DEPENDENCE_AMENDMENT.md`, resampling both sample folders and unique requirement IDs. This second interval is the conservative sensitivity result; the original sample-folder interval must not stand alone. Do not pool independent datasets as if all clusters were independent. A result on one additional corpus does not establish general superiority or originality; the prompts are Q-REST-at prior art.
