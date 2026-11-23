# OpenAlex targeted search record (2026-10-11)

This is a targeted discovery search, not a systematic review. It is intended to find near-neighbor work for the ReqTest scope and to make the search repeatable.

**Source:** OpenAlex Works API via the local `openalex_client.py` skill helper. **Run date:** 2026-10-11. Four full-text queries, 40 records requested per query, deduplicated by OpenAlex work ID; 153 unique records were returned. Raw query responses are preserved in [`openalex-search-2026-10-11.json`](openalex-search-2026-10-11.json). The queries were:

- `large language models requirements based software test generation`
- `LLM REST API test generation requirements OpenAPI`
- `requirements traceability test generation LLM software`
- `execution feedback repair generated software tests large language model`

## High-overlap records surfaced

| Work | OpenAlex DOI / record | Scope implication |
|---|---|---|
| [Retrieval-Augmented Generation for Software Requirement-Based Test Case Generation](https://doi.org/10.1109/qrs65678.2025.00022) (2025) | https://doi.org/10.1109/qrs65678.2025.00022 | Directly overlaps requirement-based test generation with RAG; full artifact and dataset need inspection. |
| [Automatic High-Level Test Case Generation using Large Language Models](https://doi.org/10.1109/msr66628.2025.00105) (2025) | https://doi.org/10.1109/msr66628.2025.00105 | Direct requirements/high-level test generation, but task granularity may differ from executable REST tests. |
| [From Requirements to Executable Tests: LLM-Based System Test Generation for REST APIs](https://doi.org/10.15388/lmitt.2026.13) (2026) | https://doi.org/10.15388/lmitt.2026.13 | Direct end-to-end requirements + OpenAPI to executable REST test overlap; author dataset is not available for exact matched replication (see artifact audit). |
| [APITestGenie: Generating Web API Tests from Requirements and API Specifications with LLMs](https://doi.org/10.1145/3793654.3793743) (2026) | https://doi.org/10.1145/3793654.3793743 | Direct task and input overlap; current public replication package available for only two example stories. |
| [RESTifAI: LLM-Based Workflow for Reusable REST API Testing](https://doi.org/10.1145/3774748.3787598) (2026) | https://doi.org/10.1145/3774748.3787598 | Recent REST API testing workflow software; inspect full paper/package before asserting distinct software integration. |
| [RESTestBench: A Benchmark for Evaluating the Effectiveness of LLM-Generated REST API Test Cases from NL Requirements](https://doi.org/10.48550/arxiv.2604.25862) (2026) | https://doi.org/10.48550/arxiv.2604.25862 | Closest public execution/mutation benchmark already used by ReqTest. |
| [REST-at: An LLM-Based Tool for Automating Traceability between Requirements and Test Cases](https://doi.org/10.1145/3793654.3793746) (2026) | https://doi.org/10.1145/3793654.3793746 | Directly overlaps requirement-to-test traceability as a tool; traceability itself is not a distinct ReqTest contribution. |
| [Requirements-Augmented Generation for Trustworthy Acceptance Testing of LLM-Based Software](https://doi.org/10.1145/3832783.3834491) (2026) | https://doi.org/10.1145/3832783.3834491 | Requirements + RAG + testing software; target is LLM systems/oracle quality rather than conventional REST services. |

## Interpretation and limits

The search reinforces that ReqTest should not claim novelty for the broad task of requirements-to-tests, REST API test generation, RAG over requirements, traceability, executable feedback, or evaluation under cost constraints. The candidate distinction is a reproducible software workflow integrating public requirements corpora, pluggable execution/mutation evaluation, paired comparison, and a hard inference spend ledger. Existing results do not show superiority over the strongest published source-grounded baseline or benchmark golden tests, so this is an integration candidate only.

OpenAlex relevance ranking is approximate; the returned set may omit work due to query wording, indexing lag, or metadata quality. This log did not apply formal inclusion/exclusion criteria, hand-screen all 153 records, snowball citations systematically, or verify each surfaced record in its primary publication and artifact. It therefore does not establish absence or originality. Re-run and extend the search before submission.

## 2026-10-12 refresh

A second OpenAlex batch with four updated queries and a 2024+ date filter returned 200 records, 190 unique IDs; targeted web discovery and primary-source checks added APIPilot and Doc2Test. See [`SEARCH_REFRESH_2026-10-12.md`](SEARCH_REFRESH_2026-10-12.md) for the queries, new direct and adjacent prior art, screen limitations, and scope consequences, and [`openalex-search-2026-10-12.json`](openalex-search-2026-10-12.json) for the selected raw records.
