# Prior-art discovery triage addendum (2026-10-12)

This addendum makes the saved search corpus easier to audit. It does **not** convert the earlier scoping search into a systematic review, and it does not establish global novelty.

## Candidate triage

`python evaluation/screen_prior_art_candidates.py` reads the frozen [`search-manifest.json`](../results/literature/systematic-refresh-2026-10-12/search-manifest.json), reconstructs OpenAlex abstracts when available, and writes [`candidate-triage.csv`](../results/literature/systematic-refresh-2026-10-12/candidate-triage.csv). It uses title and available abstract keyword rules; there are no LLM calls or network requests. The output preserves DOI, database/query provenance, abstract availability, rule label, reason, and explicit `human_screened=no` / `full_text_verified=no` flags.

| Rule-assisted bucket | Count | Meaning |
|---|---:|---|
| Priority review | 62 | Requirement, traceability, or API-test terms and an LLM term matched. |
| Adjacent review | 62 | Testing/requirements overlap without all direct-scope terms. |
| Uncertain metadata | 64 | No returned abstract/summary; title alone cannot exclude. |
| Low priority | 12 | No target-scope match in available metadata; not a definitive exclusion. |
| **Total** | **200** | DOI/title-deduplicated records from the three API searches. |

These labels are a deterministic *recall-oriented queue*, not relevance decisions. The 62/62/64/12 partition is dependent on imperfect metadata and lexical rules, so it must not be reported as human screening, PRISMA flow, included-study counts, or evidence of absence. A trained second screener and full-text inclusion/exclusion decisions remain necessary for a systematic review.

## Primary-source checks of the closest overlap

- **RESTestBench** directly evaluates LLM-generated REST tests from natural-language requirements with requirement-specific mutants. It supplies three services, 106 validated requirements in precise/vague variants, and 228 requirement-based mutations. ReqTest's use of this benchmark, mutation score, execution, and requirements as test intent is therefore not a novel evaluation concept. Primary record: [arXiv paper](https://arxiv.org/abs/2604.25862), [EASE 2026 program](https://conf.researchr.org/details/ease-2026/ease-2026-ai-models---data/9/RESTestBench-A-Benchmark-for-Evaluating-the-Effectiveness-of-LLM-Generated-REST-API-).
- **APITestGenie** generates executable integration tests from business requirements and OpenAPI with LLMs and RAG. Its public replication package covers PetShop and CatFact; its published broader industrial evaluation is not equivalent to the two public examples. This rules out novelty for the broad requirement+OpenAPI generation task, not for any unmeasured operational package property. Sources: [paper](https://arxiv.org/abs/2604.02039), [replication package](https://github.com/Andrepereira2001/ApiTestGenie).
- **REST-at** generates requirement-to-manual-test trace links, not executable tests. This is adjacent overlap for requirement/test traceability and benchmark/data reuse, rather than a feature-equivalent generation competitor. Sources: [AST 2026 publication record](https://research.chalmers.se/publication/554150), [public repository and data](https://github.com/BaoLindgren/REST-at/).
- **RESTifAI** generates reusable, CI/CD-ready REST API tests from OpenAPI, including positive and negative scenarios. Its public replication package and comparisons make it relevant API-testing software prior art, although the reported abstract does not establish the same NL-requirement-to-test input contract as RESTestBench. Sources: [paper](https://arxiv.org/abs/2512.08706), [replication repository](https://github.com/casablancahotelsoftware/RESTifAI).
- **Req2REST-Guard** is a particularly close claimed algorithmic overlap: requirement-aware REST test generation, assertion/requirement consistency checking, invalid-assertion filtering, feedback, and mutation evaluation on RESTestBench. Its DOI metadata resolves to the June 2026 EITCE proceedings record ([DOI](https://doi.org/10.1109/eitce70137.2026.11634323); Crossref metadata checked 2026-10-12), but the publisher full text was not accessible. The accessible author-uploaded ResearchGate copy carries a separate ResearchGate DOI; its text reports 74.2%/67.4% requirement coverage and 61.0% mutation score, while the service/count provenance differs from the RESTestBench snapshot audited locally. A Crossref reference-metadata audit found 23 deposited references, including numerous apparently unrelated 2026 works on advertising ranking, finance, incident diagnosis, and database tuning. This is a bibliographic-quality concern, not proof that the system or results are invalid; it lowers confidence in using that copy as reliable algorithmic prior art until the publisher version and runnable artifact are checked. Retain it as a provisional close-work lead, not a verified comparator. See the [indexed copy](https://www.researchgate.net/publication/407162719_Requirement-Aware_LLM_Testing_for_Backend_REST_APIs), [reproducible metadata audit script](audit_req2restguard_metadata.py), [captured Crossref metadata](../results/literature/req2restguard-crossref-audit-2026-10-12.json), and existing [`RELATED_WORK.md`](RELATED_WORK.md) provenance caveat.
- **Vilnius University (2026)** independently reports executable pytest generation from NL requirements plus OpenAPI on two APIs. Its publisher page says dataset download is unavailable, limiting direct replication. Sources: [publisher record](https://doi.org/10.15388/LMITT.2026.13), [open article PDF](https://www.zurnalai.vu.lt/open-series/lt/article/download/46744/42290/136366).

## Consequence for the claim

The remaining defensible claim is an evaluated software-engineering utility claim about implementation and reproducibility properties (for example, fail-closed recovery, budget enforcement, package install surface, and benchmark replay), subject to exact pinned-artifact comparisons. The triage adds no evidence of test-quality superiority. The RESTestBench golden tests and several published baselines remain stronger or mixed in current comparisons. No LLM inference was used for this addendum, so the Groq ledger and $20 project cap are unchanged.

## Unfinished work

1. Manually inspect abstracts/full texts for all candidates within a declared eligibility scope; record reasoned include/exclude decisions and resolve missing metadata.
2. Snowball references and citing works for direct candidates using indexed citation sources, record search dates and decisions, then have an independent reviewer screen a sample or the full set.
3. Pin and compare the newest nearest software releases under matched target, model, input, and evaluation conditions where artifacts permit. Current prior-art notes are not enough to infer absent operational features.
4. Obtain independent user evidence before calling package integration superior or uniquely useful.
