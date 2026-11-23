# Human-review packet integrity audit

Audit date: 2026-10-11. This checks the frozen review materials; it does not collect or analyze human ratings.

## Checks

- Reviewer-facing `annotation.csv`: 160 rows and 160 unique anonymous item IDs.
- Private key: 160 rows, balanced at 80 `reqtest_traceable_120b` and 80 `raitg_published_full` artifacts.
- Pairing: 80 unique requirement clusters; every cluster contains one artifact from each condition.
- Service stratification from the private sample manifest: 20 clusters each for httpbin, fastapi-restful, flaskr, and fastapi-task-manager.
- Every key row maps to a reviewer-facing anonymous item; no packet rows are unmapped.
- The packet source fields contain no explicit `ReqTest`, `RAITG`, `GPT-OSS`, `source-grounded`, or `traceable` markers. No missing-artifact placeholder was detected.

## Interpretation and limits

These checks support structural completeness and balance of the prepared packet. They do not establish that style-based blinding succeeded, validate the subjective rubric, or provide evidence of relative test quality. The packet remains post-hoc and exploratory. Two independent reviewers still need to rate the items before the human-evaluation question can be analyzed. Keep the private key and sample manifest separate from reviewers until rating is complete.
