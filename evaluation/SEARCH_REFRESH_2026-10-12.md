# Targeted prior-art search refresh (2026-10-12)

This is a scoped refresh, not a systematic review. It tests whether the current candidate operational distinction—hard spend caps plus safe resumable evaluation—can support an originality claim and checks for newly indexed neighboring work. No LLM inference or paid research API was used.

## OpenAlex query record

The reproducible script [`refresh_openalex_search.py`](refresh_openalex_search.py) queried the OpenAlex Works API, publication date 2024-01-01 onward, date-descending order, 50 results per query:

1. `natural language requirements executable REST API tests LLM`
2. `LLM requirements-based software testing mutation testing requirements`
3. `LLM generated test generation cost budget checkpoint recovery`
4. `REST API test generation OpenAPI RAG LLM execution feedback`

The API returned 50 records per query (200 query-result occurrences), with **190 unique OpenAlex work IDs**. The query-level API counts were 6,750; 4,361; 2,211; and 56. Raw selected metadata is preserved in [`openalex-search-2026-10-12.json`](openalex-search-2026-10-12.json). We title-screened recent testing/API/requirements/cost terms for likely overlap and then checked primary publisher, arXiv, conference, and source-code materials for relevant candidates. This is keyword/relevance screening, not dual screening or full-text assessment of all 190 works; the per-query limit and index ranking can omit important records.

## Newly surfaced/confirmed high-relevance work

| Work | Observed overlap | Scope limit relative to ReqTest |
|---|---|---|
| [APIPilot: REST API Testing with Verified LLM-Inferred Dependencies and Response-Driven Refinement](https://arxiv.org/abs/2608.17546), submitted 2026-08-18 | Execution-validates LLM-inferred API dependencies, constructs coverage-aware workflows from validated graphs, and uses response-driven runtime refinement; reports 16 real-world APIs, 92.3% average operation coverage, 88.1% workflow success, and compares with RESTifAI, AutoRestTest, and KAT. The paper links a public replication package. | Starts from OpenAPI and targets API operation/workflow exploration; the inspected abstract/full text does not establish ReqTest-style natural-language requirement IDs paired with requirement-specific mutants. It is highly relevant to execution feedback and inference-grounded API test generation, but is not a matched quality baseline for ReqTest's requirements task. |
| [Doc2Test: An Industrial Multi-agent Framework for Document-Driven End-to-End Selenium Test Generation](https://doi.org/10.1145/3832783.3834507), ASE 2026 Industry Showcase | Recent document/requirement-driven test software with analysis, UI context, code generation, and a self-healing loop; conference listing reports 90 runs, 180 injected regressions, and token-use reduction against a zero-shot baseline. | Browser/UI tests rather than API tests. Its main industrial system and some applications are under NDA, so it does not provide an openly reproducible direct benchmark in the conference listing. This still weakens claims that an integrated requirements-to-executable-tests workflow is distinctive. The scheduled showcase date is 2026-10-13, after this audit date; the evidence used here is the public program/abstract, not a presentation observation. |
| [CGTest: A hybrid coverage-guided framework for cost-effective unit test generation](https://doi.org/10.1016/j.jss.2026.113055), 2026 | Explicitly targets token/time cost in LLM unit-test generation and uses search-based pre-generation/coverage to reduce LLM calls and redundant tests. | Unit testing, not natural-language requirements/API mutation testing; cost reduction rather than an enforceable cumulative dollar limit. It demonstrates that cost-aware generation is already a research direction, but does not establish equivalent hard-cap software. |
| [LLM-Based Test Generation: Information Sources, Generation Strategies, and Quality Evidence](https://arxiv.org/abs/2610.05001), 2026-10-04 | Survey of 95 records through 2026-09-29; distinguishes coverage, reference agreement, and requirement-violation detection, and identifies independent oracle assessment and budget-aware generation as research directions. | Narrative survey, not a comparable software package. It supplies a current evidence framework, not a novelty verdict for ReqTest. |

## Consequence for the project claim

The search does not support a new generation method claim. Requirements-driven test generation, REST API generation, execution feedback, mutation evaluation, evidence-grounded generation, and budget-aware generation all have established neighboring work. A hard monetary preflight cap and metadata/content-validated resume are operationally useful and were observable differences against the inspected RAITG/RESTifAI implementations; ASSERT already demonstrates durable resume, while its pinned estimator is token-based and advisory. That implementation intersection remains a hypothesis about software utility, not proof of uniqueness or superiority. Broader repository search, exact artifact review, independent installation/use, and user-value evaluation are still required.

## Search limitations

- One bibliographic index (OpenAlex) was used for the reproducible query batch. Web discovery found APIPilot and Doc2Test; these manual add-ons are not represented as query hits unless present in the saved OpenAlex JSON.
- No formal eligibility criteria, dual title/abstract screening, backward/forward citation review, or complete full-text screening of all results was done.
- Conference abstracts, preprints, and tool repositories differ in evidence quality; reported claims above are authors'/conference summaries unless a specific artifact/source audit is cited.
- This search cannot establish absence of prior art or “prove” global originality.
