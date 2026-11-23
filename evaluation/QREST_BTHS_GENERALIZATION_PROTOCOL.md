# Q-REST-at BTHS second-corpus prompt comparison

Frozen before Groq inference. This evaluates whether the same-model prompt-package effect observed on Mozilla carries to a second corpus distributed by the pinned Q-REST-at repository. It is a generalization check on one additional corpus, not a new method or a new independent research system.

## Data and comparator

- Source: `Q-REST-at/Q-REST-at` at `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`.
- Dataset: the ten official `data/BTHS/{01..10}` samples, including each sample's RE.csv, associated ST.csv catalogue, mapping.csv, and the published `MIS_NONE_BTHS` PT6 predictions.
- Data and outputs remain in ignored `data/cache/`; upstream corpus provenance and redistribution terms are not independently established, so the software does not redistribute them.
- Verify row counts, candidate IDs, mappings, and baseline predictions against the pinned source before inference. If integrity checks fail, stop and amend this protocol before inference.

## Inference conditions

- Two prompt arms: exact pinned Q-REST-at DEFAULT and PT6 system/user templates, reusing `QREST_TRACE_LINK_PROMPT_PROTOCOL.md`'s serialization and provider settings.
- Same Groq `openai/gpt-oss-20b`, temperature 0.1, reasoning effort `low`, maximum 512 completion tokens; no RAG or chain-of-thought collection.
- One fresh run per prompt arm, all requirements across the ten BTHS samples. No carry-over of Mozilla outputs.
- Per-arm model allowance $0.25; shared project ledger remains hard-capped at $20.

## Outcomes

Primary: DEFAULT-minus-PT6 difference in equal-sample mean link-level F1 on the same ten BTHS clusters. Use a paired 10,000-replicate sample-cluster bootstrap, seed `20261015`. Report both prompts' precision, recall, pooled F1, validity, unknown IDs, pair counts, cost, and latency. Secondary: per-requirement exact-set agreement and mean Jaccard. Also compare each arm descriptively against pinned published Q-REST-at Mistral PT6 predictions. Do not pool Mozilla and BTHS samples into a single independent sample or claim broad external validity from two corpora.

The prompt packages are both established Q-REST-at prior art. Even a repeated prompt-package effect does not establish ReqTest method novelty or general software superiority.

## Reproduction

1. `python evaluation/prepare_qrest_bths.py`
2. `python evaluation/run_qrest_trace_link.py --dataset BTHS --run-id run1 --resume`
3. `python evaluation/run_qrest_trace_link.py --dataset BTHS --run-id default --resume`
4. `python evaluation/analyze_qrest_bths.py`

The runner requires `GROQ_API_KEY`. Per-arm cap is $0.25 and the shared hard project cap is $20. No paper is drafted by this workflow.
