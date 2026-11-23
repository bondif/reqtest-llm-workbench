# Blinded human review of ReqTest and published RAITG tests

**Frozen:** 2026-10-11, before creating the randomized review packet and collecting ratings. This is a post-hoc exploratory human study: the test artifacts and mutation results are already known. Do not call it a preregistered or confirmatory evaluation.

## Question and comparison

Do independent reviewers rate requirement coverage, test correctness, unsupported claims, or actionability differently between ReqTest traceable tests generated with Groq GPT-OSS 120B and RAITG v5's published source-grounded (full) test artifacts?

The sample frame is the same 172 requirements across httpbin (49), FastAPI-restful (40), Flaskr (43), and FastAPI Task Manager (40) in the public RAITG v5 corpus. Use a simple random sample of 20 requirements without replacement from each service (80 requirement clusters, 160 test artifacts). The fixed selection seed is `20261011`. Both methods are represented once per selected requirement. Include their original generated code, even when it fails the benchmark's valid-service check; this packet evaluates human judgments of requirement and test quality, while executable correctness remains separately measured by the published mutation results.

## Blinding and rating

Shuffle all 160 artifacts under anonymous IDs and retain the condition/service/requirement mapping only in the separate key file. The rating CSV contains requirement context and test source, but no method name, model, generation metadata, or reference implementation. Code style may reveal a method, so blinding is partial rather than guaranteed. Two reviewers should independently score every item without discussing ratings before submission. They may leave a score blank when they cannot assess an item and should explain that in comments.

Use integer scores from 1 to 5:

- **Requirement coverage:** 1 = misses the central behavior; 5 = checks all important behaviors stated in the requirement.
- **Test correctness:** 1 = materially incorrect or likely to fail for the specified behavior; 5 = semantically correct and well formed for the requirement.
- **Unsupported claims:** 1 = no material behavior is assumed beyond the requirement; 5 = several important behaviors or expected results are unsupported. Lower is better.
- **Actionability:** 1 = not usable as a test without substantial redesign; 5 = actionable test with only routine environment configuration.

Judge the requirement and source code supplied in the packet, not the identity or perceived quality of the method. Do not execute code during rating; use the benchmark's separate execution/mutation results for runtime behavior.

## Analysis

The primary outcome is paired test-correctness rating (ReqTest minus published RAITG). First average each artifact's scores over its available reviewers, then form within-requirement pairs; only reviewers who scored both methods for that requirement contribute a paired reviewer rating. Report equal weight per service, service-stratified paired 10,000-replicate bootstrap intervals (seed `20261011`), paired reviewer counts, and per-service estimates. A positive difference with a 95% interval entirely above zero supports a higher human-rated correctness score on this sample only. Report requirement coverage and actionability as secondary outcomes with positive differences favorable to ReqTest; for unsupported claims use published-RAITG minus ReqTest so a positive difference is favorable to ReqTest. Also report paired win/tie/loss counts.

Report linear-weighted Cohen's kappa for each reviewer pair and rubric item using overlapping anonymous item IDs; show missingness and rating counts. Do not interpret non-significant differences as equivalence. Do not extrapolate to all APIs, other models, or RAITG's method under new inference conditions. Human ratings complement, and do not replace, the 120B mutation result, which favors the published RAITG full artifacts on its primary score.

## Reproduction

1. From the project root, run `python evaluation/prepare_raitg_human_review.py`.
2. Share only `results/raitg-four-service-120b/human-review/annotation.csv` and `reviewer-guide.md` with reviewers. Keep `private/unblinding-key.csv` and `private/sample-manifest.json` private until rating is complete.
3. Collect separate copies of the completed annotation CSV from two reviewers, assign reviewer IDs, and combine them without changing anonymous item IDs.
4. Run `python evaluation/analyze_raitg_human_review.py --ratings <combined.csv> --key results/raitg-four-service-120b/human-review/private/unblinding-key.csv --out results/raitg-four-service-120b/human-review/analysis.json`.

The preparation and analysis use no model inference. The packet and its key are local study materials, not paper text.
