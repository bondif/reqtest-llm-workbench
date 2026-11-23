# QRS 2025 RAG requirement-based test-generation overlap audit

Audit date: 2026-10-11. This is a focused check of a direct topical overlap, not a full-paper replication or systematic search.

## Work identified

Zhiyao Wang, Xiujing Guo, and Tatsuhiro Tsuchiya, “Retrieval-Augmented Generation for Software Requirement-Based Test Case Generation,” QRS 2025, pp. 108–119, DOI [10.1109/QRS65678.2025.00022](https://doi.org/10.1109/QRS65678.2025.00022). Crossref confirms the DOI, title, authors, and pages in its [work metadata record](https://api.crossref.org/works/10.1109/QRS65678.2025.00022). The QRS proceedings record lists the authors, title, and pages ([DBLP proceedings listing](https://dblp.org/db/conf/qrs/qrs2025.html)), but its electronic-edition link is misassigned to adjacent paper DOI `.00023`.

## What this establishes

The title and available abstract-level descriptions establish a direct overlap with ReqTest's use of retrieval-augmented generation to produce tests from software requirements. Abstract-level descriptions report two open-source datasets and comparisons to manually written tests. These details have not been checked against the complete paper, and must be treated as metadata-level rather than independently verified protocol details.

## Access and artifact check

- Opened the DOI/IEEE record; the page presented a JavaScript/robot verification screen, so the full paper could not be reviewed through this route.
- Followed the proceedings record's Unpaywall link; retrieval failed at the provider redirect.
- Targeted web searches for the paper title and likely code/data artifacts did not locate a project repository or downloadable dataset. This records the bounded search result; it does not establish that no artifact exists.
- No implementation, dataset, or result from this paper was run or reproduced. No Groq inference was used.

## Consequence for ReqTest claims

Requirement-based RAG test generation is established prior art and must not be claimed as ReqTest's novel method. At most, ReqTest may describe its current software integration—paired prompt/RAG controls, structured evidence-bearing outputs, public-corpus evaluation, RESTestBench mutation adapter, spend accounting, and review export—as a candidate workflow contribution. The QRS overlap means this requires a detailed full-text comparison and runnable-artifact search before submission. Existing ReqTest results do not establish superiority over this paper, and the paper's artifact availability remains unresolved.

## DOI correction and second artifact search (2026-10-11)

A follow-up Crossref metadata check resolved a DOI mismatch in the QRS proceedings page. The correct DOI for this title is **10.1109/QRS65678.2025.00022**; Crossref returns the matching title, authors, and pages 108–119. DOI `.00023` belongs to the adjacent paper *BFGen: Basic Flow Generation for Refining Requirements via LLM and Relational Graph Attention Networks* (pp. 120–131). The DBLP QRS 2025 page's electronic-edition link under this title redirects to `.00023`/IEEE record 11173464, so that publisher link is misassigned and must not be cited for this paper. The correct Crossref record also gives IEEE article number 11173474; the full-text page remains inaccessible through the available browser view.

The corrected-title/DOI search again located the author bibliographic record and abstract-level summaries but no public source repository or downloadable dataset. The full-text availability question remains unresolved; do not infer implementation details beyond the abstract. This correction supersedes the DOI and IEEE-link statements in the earlier part of this audit.

## Institutional and publisher access follow-up (2026-10-11)

- Searched the authors' institutional publication records; Osaka's researcher portal lists the paper, but the record fetch timed out and exposed no downloadable manuscript or software link in the indexed entry.
- Requested the Crossref-listed IEEE staging PDF route and the corrected IEEE Xplore article page. The staging route returned a bot-verification page instead of PDF bytes; the publisher page did not expose usable full text in this environment.
- Exact-title searches paired with `github`, `code`, and `dataset` again found no public replication repository or dataset. Search results are not proof that no artifact exists.

This follow-up did not change the assessment: the work is a direct conceptual overlap, while full-text method comparison and artifact-level replication remain unavailable.
