# Graph-centric requirements-testing overlap audit

Audit date: 2026-10-11. This is a focused scoping check, not a full-paper review or a systematic search.

## Bibliographic record

Zhiyao Wang, Xiujing Guo, and Tatsuhiro Tsuchiya, “Graph-Centric Approaches for Coverage Optimization in Software Requirement Testing,” COMPSAC 2025, pp. 1270–1280, DOI [10.1109/COMPSAC65507.2025.00160](https://doi.org/10.1109/COMPSAC65507.2025.00160). [Crossref metadata](https://api.crossref.org/works/10.1109/COMPSAC65507.2025.00160) confirms the title, authors, venue, pages, and DOI. The author record lists this as peer-reviewed COMPSAC 2025 work ([ResearchMap](https://researchmap.jp/tatsuhirotsuchiya72?lang=en)).

## Relevance and evidence level

The title alone establishes a close overlap in software requirement testing and coverage optimization. Search-indexed abstract summaries describe graph-centric requirement/test traceability and test-case generation, but those summaries are secondary and could not be checked against the full paper. I found no source repository or downloadable dataset in targeted exact-title/DOI searches; this is not proof that none exists.

The accessible primary metadata does not establish whether the method uses LLMs, targets REST APIs, produces executable tests, or is evaluated with mutation testing. No implementation or comparison was run. Consequently this paper prevents a broad claim that ReqTest is the first requirements-to-test coverage workflow, but it does not yet establish method-level equivalence.

## Follow-up needed

Obtain the full paper and any supplemental materials; record whether graph nodes/edges, input artifacts, generated tests, and evaluation datasets overlap with ReqTest. If it includes executable requirement-derived tests, identify a shared public corpus and test oracle before considering a matched comparison.
