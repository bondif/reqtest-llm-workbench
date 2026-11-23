# Direct prior-art audit: high-level test generation from requirements

Audit date: 2026-10-11. This is a focused source audit, not a systematic review.

## Finding

Masuda et al., [“Generating High-Level Test Cases from Requirements using LLM: An Industry Study”](https://arxiv.org/abs/2510.03641), is a direct task-level prior work. It accepts natural-language requirement documents and generates natural-language high-level test cases. Its proposed GHL method first asks an LLM to identify test-design techniques and then generates cases for each technique; GHL-F adds combinations of functions. This overlaps the central requirements-to-tests idea and the project’s reasoning/prompt decomposition axis. Consequently, neither requirement-to-test generation, explicit intermediate test-design steps, nor a packaged prompt workflow is original by itself.

The study reports GPT-4o, temperature zero, three runs per condition, and eight requirement documents across Bluetooth and Mozilla. Its sources table gives 358 high-level reference cases (Bluetooth: AVRCP 118, BAP 119, HFP 83, VDP 38; Mozilla: Bookmarks 22, Themes 19, Password Manager 22, History 11). Requirement and reference sources are linked in the paper, including Bluetooth SIG documents and archived Mozilla test-case pages. The article describes its method as an alternative to domain-specific RAG.

## Published result and comparability limits

The paper compares generated and reference case descriptions using embedding cosine similarity with a 0.7 threshold, then reports macro-style precision/recall/F1 and generation time. The paper reports GHL-F recall of 0.84 for Bluetooth and 0.37 for Mozilla in its detailed tables; the abstract/conclusion state 0.81 and 0.37. This discrepancy is retained rather than silently resolved. The reported scores are not comparable to ReqTest’s Req2Test token-F1, schema checks, or RESTestBench mutation scores: datasets, output abstraction, metric, and model differ. The published paper uses GPT-4o and OpenAI text-embedding-3-small; a Groq-only same-model reimplementation would be a new matched study, not a reproduction of the paper’s numbers.

The public paper specifies prompts and cites publicly reachable source documents/test pages, but this audit did not locate an author-maintained runnable implementation or a packaged, versioned dataset with a redistribution license. Public URLs alone do not prove that source files can be redistributed. Any reuse must preserve provenance and verify the terms for each source; keep downloaded source materials outside the ReqTest distribution unless their licenses permit it.

## Implications for ReqTest

ReqTest’s stronger differentiators remain software integration properties: source-linked structured artifacts, a cross-language public Req2Test runner, executable REST requirement/mutant evaluation, and cumulative inference-budget accounting. They are useful engineering features, but the existing results do not prove that this bundle is unique or superior. The strongest remaining research-facing check is a frozen, same-model, same-input comparison on an accessible public corpus, using the GHL two-stage design-technique prompt as a reimplemented comparator and a preregistered shared metric. It must be labeled a reimplementation because exact author outputs, model and embedding stack, and versioned data package were not found. A separate execution-based benchmark remains necessary to support test effectiveness.

## Source

- Masuda, S., Kouzawa, S., Sezai, K., Suhara, H., Hiruta, Y., & Kudou, K. (2025). *Generating High-Level Test Cases from Requirements using LLM: An Industry Study*. [arXiv:2510.03641](https://arxiv.org/abs/2510.03641); [full text](https://www.researchgate.net/publication/396250083_Generating_High-Level_Test_Cases_from_Requirements_using_LLM_An_Industry_Study).
- Dataset source URLs and counts are from the paper’s Table I. The GHL-F metrics and method details are from its Sections III–VI and Tables IV–VI.
