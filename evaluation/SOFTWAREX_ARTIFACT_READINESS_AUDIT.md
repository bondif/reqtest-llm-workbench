# SoftwareX software-artifact readiness audit

Audit date: 2026-10-12. Scope: the software distribution and its reproducibility/support materials only. No manuscript has been drafted.

## Guidance checked

The current ScienceDirect SoftwareX author-guide URL returned HTTP 403 to the research browser on the audit date, so its latest exact wording could not be verified directly. A 2025 capture of the SoftwareX guide describes two submission parts (a short descriptive paper and an open-source software distribution with support material), journal-specific templates, a publicly available GitHub repository, a README/license, and a `repo/src` source layout ([archived guide capture](https://www.scribd.com/document/1037373474/Guide-for-authors-SoftwareX-ISSN-2352-7110-ScienceDirect-com-by-Elsevier)). The journal's own [SoftwareX GitHub organization](https://github.com/ElsevierSoftwareX) contains archived software-publication repositories. Treat the `src` layout item as a release-fit check to reverify against the live author guide before submission.

## Evidence in the current workspace

| Artifact criterion | Current evidence | Status |
|---|---|---|
| Open-source license | Root `LICENSE` and `pyproject.toml` declare MIT | Present |
| Purpose, install, and use documentation | Root `README.md` gives purpose, Python floor, quick install, CLI examples, inference/budget behavior, evaluation caveats, and links to reports/protocols | Present; broad and detailed |
| Installable software | Fresh current-checkout PEP 517 build produced `reqtest-0.1.0-py3-none-any.whl` (67,380 bytes, SHA-256 `e34421d4d00f9b65c4468b55c575854a294734b2bdcb43bb8f2e66db23a7dd6b`). Isolated install and CLI run from outside checkout succeeded; installed schema compaction retained OpenAPI `maxLength`. Earlier audit also exercised Windows and WSL. | Verified for recorded environments and offline evaluator path; see [`../results/package-audit-20261012-v4/REPORT.md`](../results/package-audit-20261012-v4/REPORT.md) |
| Runtime dependencies | No mandatory dependencies; data, development, and Alloy dependencies are optional extras | Explicit in package metadata and wheel audit |
| Functional and evaluation support | 112 source tests passed in the current workspace rerun; RESTestBench checker and official replay verified selected generated artifacts and all 40 requirement-level outcomes/source hashes | Verified for those recorded paths; not all external service setups |
| Public source location and immutable version | This workspace has no `.git` directory or remote metadata, and no public repository URL or release tag is recorded in the package metadata | **Missing from available evidence** |
| `src/` repository layout | Python package currently resides in root `reqtest/`; no `src/` directory exists | Fit risk against the 2025 guide capture; confirm live guidance before deciding whether to reorganize |
| Citation and release metadata | No `CITATION.cff`, CodeMeta record, or release DOI is present. Current version is `0.1.0`; author metadata is the generic `ReqTest contributors` | Incomplete for a citable public release; real author and repository identifiers are not available here |
| Supporting distribution | Source, tests, benchmark adapters, evaluation protocols, and reports are in the workspace; a clean public release archive and stable download URL are not present | Exists as workspace material, not yet released |

## Release implications

The software is installable and its tested benchmark paths are reproducible from the current workspace, but the available state is not a complete public SoftwareX software release. The direct blocker is the lack of a versioned public source repository/release location in this workspace. Author attribution and the final support-contact/repository metadata also cannot be completed from the available package state. Do not interpret a locally installed wheel or a populated `results/` directory as evidence that a citable release has been published.

No source-layout refactor is made by this audit: moving `reqtest/` would affect package imports and the many pinned evaluation scripts, while the current author-guide wording could not be checked live. The next release-preparation step should verify the live SoftwareX guide, decide whether to preserve or migrate the source layout, and create a clean, versioned repository/archive with complete attribution and citation metadata. These steps are separate from writing the paper.


### Current package continuation (2026-10-12)

A rebuilt 67,380-byte wheel with SHA-256 `e34421d4d00f9b65c4468b55c575854a294734b2bdcb43bb8f2e66db23a7dd6b` installed in an isolated Windows Python 3.13 environment. Its compact OpenAPI schema summary retains `maxLength`; 112 source tests pass. This strengthens local packaging/regression evidence only and does not resolve the missing public repository, release, and citation metadata listed above.
