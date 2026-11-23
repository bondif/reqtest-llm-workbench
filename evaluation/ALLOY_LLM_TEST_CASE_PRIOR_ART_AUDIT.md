# Direct prior art: LLM-generated tests for formal specifications

Audit date: 2026-10-11. This source was identified while searching for an untouched public benchmark; it directly narrows ReqTest's research claim.

## Verified source and artifact

- Cunha and Macedo, “Validating Formal Specifications with LLM-generated Test Cases,” FM 2026 Research Track; [conference record](https://conf.researchr.org/details/fm-2026/fm-2026-research-paper/14/Validating-Formal-Specifications-with-LLM-generated-Test-Cases), [preprint](https://arxiv.org/abs/2510.23350), [public GitHub artifact](https://github.com/haslab/Alloy-LLM-Testing).
- The artifact is published on [Zenodo](https://zenodo.org/records/18785526) as open access under CC BY 4.0. The downloaded archive is 26,231,542 bytes; SHA-256 and copied-file inventory are recorded in `data/cache/alloy-llm-testing/` notes to be added with the evaluation protocol.
- The prepared dataset has four Alloy models and 43 natural-language requirements. The paper generates three positive and three negative instances per requirement (258 total) and uses AlloyTools to check syntax, satisfiability, oracle consistency, prior-requirement consistency, and detection of incorrect specifications.
- The artifact includes zero-, one-, and few-shot prompts, model snapshot, AlloyTools JAR, analysis scripts, and precomputed outputs. The paper reports GPT-5 few-shot generated 247/258 valid instances (96%) and evaluates non-determinism, model choice, and error detection.

## Overlap with ReqTest

This is direct prior art for inference-only generation of test artifacts from natural-language requirements, with solver-based validation against requirement oracles and erroneous specifications. The output target differs: Alloy instance commands for formal domain models rather than executable application/API tests. RESTestBench and RAITG remain closer task-level competitors for the current REST API software. Together these works rule out novelty claims for the general idea “LLM + natural-language requirement -> test cases,” for few-shot prompting, or for validating generated cases against an oracle.

A supportable distinction for ReqTest, if external users can reproduce it, remains software integration across traceable structured specifications, mainstream code test frameworks, retrieval and OpenAPI prompt ablations, a RESTestBench adapter, human-review export, and cumulative spend enforcement. This is a scoped software-workflow claim, not algorithmic novelty. Existing results still do not demonstrate advantage over published artifacts. Any Alloy evaluation would test portability on a second task family; it could not establish novelty and must be explicitly described as an extension to an already published benchmark.

## Execution feasibility

Zenodo metadata confirms CC BY 4.0 and open access. The artifact states it requires Java 17+, Python 3.11+, JPype, and the Alloy solver. The host initially selected Java 8, which fails with class-file version 61. A verified Temurin 17 JRE was downloaded to the ignored cache, its SHA-256 checked against the upstream checksum, and JPype successfully initialized it with the Alloy JAR. Available disk at the resource check was approximately 1.3 GB, so only selected artifact files were extracted.

No reuse of artifact code or data should be redistributed without preserving the attribution and license. The local cached archive is research input only.
