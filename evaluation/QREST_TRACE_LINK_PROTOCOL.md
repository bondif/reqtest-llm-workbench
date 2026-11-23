# Q-REST-at Mozilla trace-link matched evaluation

Status: protocol frozen before ReqTest inference. This is a scoped extension of the requirements/test-traceability evaluation, not a confirmatory test of full ReqTest quality or a novelty claim.

## Research question

Can ReqTest's inference client and traceability prompt identify gold requirement-to-system-test links on the public Mozilla subset more accurately than the published full-precision Mistral-7B Q-REST-at artifact, at lower inference cost? The comparison reuses the same requirement/test pairs, candidate test catalogues, gold mappings, and link-level metric. It is cross-model: ReqTest uses Groq GPT-OSS 20B, while Q-REST-at reports Mistral-7B-Instruct-v0.2. Any result is benchmark- and model-specific.

## Dataset and pinned artifacts

Use the ten official 25-requirement Mozilla sample folders (`01`–`10`) from Q-REST-at, repository commit `44bfd2526c1d2affac0afb9fe41b52ebcf94583d`. Each sample includes RE.csv, its complete associated ST.csv catalogue (test count varies by sample), and mapping.csv. Compare every requirement against every test in that sample's catalogue; the pinned samples contain 5,300 binary pairs total. The upstream Q-REST-at `MIS_NONE_MOZILLA` output for each corresponding sample supplies the published full-precision Mistral link prediction. Recompute every baseline metric from these raw links and mappings before making any comparison. ReqTest will use the pinned Q-REST-at `system/list/PT6.txt` and `user/list/PT6.txt` prompts and reproduce their expected list-of-test-IDs response.

The repository carries an MIT LICENSE, but upstream provenance/licensing of embedded Mozilla test corpus records is not independently clear. The preparation script stores data and upstream outputs only in ignored `data/cache/`; do not package or redistribute them. The benchmark report records file hashes, commit, row counts, and the licensing boundary.

## Inference condition

One request per requirement per official sample (250 requests; overlapping requirement IDs in different sample catalogues are preserved as separate cases). The complete sample-specific test catalogue is supplied to each request. ReqTest calls Groq `openai/gpt-oss-20b`, temperature 0.1, reasoning effort low, and maximum 512 completion tokens. It requests the PT6 list of linked test IDs; no JSON-object wrapper is requested. No fine-tuning, RAG, or chain-of-thought collection is used. This matches Q-REST-at's PT6 prompt and sampling temperature; provider/model and low-reasoning setting differ and are recorded.

Use the same local ReqTest budget ledger and project ledger. The incremental study/model cap is $0.90; the hard project-ledger ceiling remains the user's $20 cap. The cost client reserves prompt-byte upper bound plus all 512 completion tokens before every request and saves each response before advancing. Resume only missing `(sample_id, requirement_id)` tuples. If either cap refuses a request, stop and report incomplete arms; do not compare partial scores. No hidden reasoning is collected; only the provider-visible final response and token usage are retained.

## Outcomes and analysis

Primary: binary link micro-F1 per sample, averaged equally over the ten official sample folders; paired difference versus the upstream `MIS_NONE_MOZILLA` predictions on those exact folders. Secondary: precision, recall, balanced accuracy, exact mapping-set match per requirement, valid list/known-ID rate, false-link rate, per-sample cost and latency. The unit for uncertainty is the official sample folder (10 clusters), not each of the 5,300 dependent pair decisions. Report a paired sample-cluster bootstrap interval and paired permutation/sign results descriptively. If baseline recomputation does not reproduce the values in Q-REST-at's own per-sample artifacts, investigate before comparing.

## Validity boundary

This task predicts trace links to existing manual test cases. It does not generate new executable tests or establish that linked tests adequately implement their requirements. Q-REST-at is direct prior art, and this is a cross-model benchmark comparison, not a claim that ReqTest's method is original. Ten overlapping random subsets come from one Mozilla corpus; one Groq generation per case and ten sample clusters limit generalization. Report those constraints even if the point estimate favors ReqTest.

## Reproduction

1. `python evaluation/prepare_qrest_trace_link.py`
2. `python evaluation/run_qrest_trace_link.py --resume` (requires `GROQ_API_KEY`; hard study cap is $0.90)
3. `python evaluation/analyze_qrest_trace_link.py`

No paper drafting is part of this benchmark.
