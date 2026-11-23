# Q-REST-at AMINA evidence-gate evaluation protocol

Status: frozen before downloading or inspecting the AMINA requirement/test files. Date: 2026-10-12.

## Question and claim boundary

Does a deterministic exact-span evidence gate improve the precision of LLM-predicted requirement-to-test links on the previously unused AMINA corpus, and what recall/F1 does it trade away? This is an exploratory, single-model, held-out benchmark replication. It cannot establish general superiority or method originality. The gate is an engineering validation component; evidence explanations and requirements-to-test trace links already have direct prior art (including REST-at and TraceLLM).

## Corpus and holdout

Use only the public AMINA corpus and its pinned published Q-REST-at reference outputs from commit `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`. The upstream repository license and rights to redistribute corpus contents are not assumed; data remain in ignored local cache, and this repository stores only source provenance, hashes, aggregate results, and code. AMINA was not used in the prior ReqTest analyses. The ten official sample folders are treated as repeated resamples, not ten independent projects. Primary uncertainty resamples sample folders and unique requirement texts; small/overlapping requirements will be reported explicitly.

## Arms

1. Published Q-REST-at AMINA MIS_NONE baseline (Mistral-7B-Instruct-v0.2 full precision, existing saved outputs).
2. GPT-OSS 20B, Groq inference, same published PT6 prompt, no retrieval, no chain-of-thought, temperature 0.1, low reasoning effort; this is an exact prompt/model replication reference.
3. GPT-OSS 20B, identical settings and candidate inputs, but a frozen evidence-output prompt. It returns candidate test IDs with two short verbatim spans: one from the current requirement and one from that test. The gate accepts a link only when both supplied nonempty spans occur case- and whitespace-normalized in their respective source fields. Malformed outputs, unknown IDs, or ungrounded spans are rejected. No LLM judge is used.

Arm 3 is not causally compared to Arm 2 as an isolated gate effect because their response formats/prompts differ. Report its pre-gate and post-gate scores as a paired software ablation; describe this as an exploratory pipeline comparison, not a randomized intervention effect.

## Outcomes and analysis

Primary outcome: micro precision of Arm 3 links after deterministic evidence gating, paired against the published AMINA baseline. Secondary: micro recall/F1, per-requirement macro precision/recall/F1, link yield, exact-span acceptance fraction, JSON/schema failure rate, total reported Groq spend, and pre-gate versus post-gate metrics. Score only against official mapping files using the upstream candidate universe; preserve all zero-link requirements. Report both pooled link counts and the mean across ten sample folders. The uncertainty analysis resamples sample folders and unique requirement IDs jointly with 10,000 fixed-seed replicates; because folder samples overlap, this is a sensitivity interval, not a population guarantee. No significance-based success threshold is used.

## Inference and cost controls

No training, fine-tuning, or local model inference. No chain-of-thought request and no RAG. Groq API only. Project-wide cumulative hard cap remains USD 20.00. Before any API call, require the authoritative project ledger to show at least USD 1.00 remaining; set a separate incremental model-arm cap of USD 0.75, and stop if the inference client refuses the reservation. Never print the API key. Use resumable row-level checkpoints; do not repeat completed cases. If the token estimate exceeds the incremental cap, stop before inference and report why.

## Reproducibility and deviations

Record pinned source commit, prompt and script hashes, model identifier, parameters, request usage/cost, errors, and exact corpus counts in cache manifest/results. Keep the original protocol unchanged. Any deviation is appended with date and rationale before seeing outcome metrics. Do not change prompts, filters, scoring, or primary outcomes after inspecting generated results.
