# ReqTest–RAITG Task Manager execution comparison

## Result

This 40-requirement, 54-mutant comparison does **not** establish general superiority or originality. ReqTest traceable performed better than the same-model RAITG prompt arms in this run, but did not outperform RAITG's published source-grounded artifacts on the primary mutant measure. The latter is a post-hoc same-harness check and its confidence interval is wide.

| Arm | Model / provenance | Valid requirements on original | Mutants killed (of 54) | Mean paired requirement–mutant score |
|---|---|---:|---:|---:|
| RAITG requirement-only | Groq GPT-OSS 20B, same-model replication | 2/40 | 4/54 | 0.19% |
| RAITG source-grounded | Groq GPT-OSS 20B, same-model replication | 2/40 | 5/54 | 0.32% |
| ReqTest traceable | Groq GPT-OSS 20B | 30/40 | 22/54 | 6.48% |
| ReqTest OpenAPI contract | Groq GPT-OSS 20B | 32/40 | 22/54 | 7.59% |
| RAITG published requirement-only | Claude Sonnet 4.6 artifacts, same-harness post-hoc | 31/40 | 17/54 | 2.08% |
| RAITG published source-grounded | Claude Sonnet 4.6 artifacts, same-harness post-hoc | 29/40 | 53/54 | 8.01% |

The primary paired, requirement-cluster bootstrap comparison found a ReqTest traceable advantage over the same-model RAITG requirement-only arm of **6.30 percentage points** (95% percentile CI 4.21–8.47) and over its source-grounded arm of **6.16 points** (CI 4.17–8.19). ReqTest traceable's valid-on-original rate was 75%, versus 5% for these two GPT-OSS RAITG arms. These results are conditional on one small benchmark application, one model, and a post-hoc corpus already used by RAITG. RAITG's two same-model arms produced many empty, slow, or failing tests in this setup, so the comparison is primarily evidence of the behavior of these exact runs, not a stable ranking of the systems.

The post-hoc comparison to published RAITG outputs gives a different picture. ReqTest traceable minus published RAITG source-grounded had a mean paired score difference of **−1.53 points** (95% CI −10.37 to 5.74); valid-on-original was 75% vs 72.5%. ReqTest traceable minus published RAITG requirement-only was **+4.40 points** (CI 1.71 to 7.04), while valid-on-original was 75% vs 77.5%. The bootstrap interval for the validity difference crossed zero in both comparisons. Neither comparison meets a claim of superiority on both outcome and validity.

Within ReqTest, the contract arm's paired difference from traceable was **+1.11 points** (95% CI −0.97 to 3.47) in requirement–mutant score, with a **+5-point** validity difference (CI −10 to 20). This single-sample ablation does not show a clear contract-context benefit.

## Reproduction and provenance

The fixed sample is RAITG v5 commit `aede3cdff9f1050b428610fa3f4ee82c4870c709`; the corpus contains all 40 Task Manager requirements and all 54 frozen SUT4 mutants. Dataset, mutant, and source hashes plus environment versions are in [`sample-manifest.json`](sample-manifest.json). Inference was Groq `openai/gpt-oss-20b`, temperature zero, through ReqTest's cost-reserving client. The four generated arms cost **$0.193**; the project-wide ledger after the run was **$3.527 of the $20 ceiling**. No private key or chain-of-thought is stored.

The shared scorer runs each arm against a clean SUT copy, resets an in-memory SQLite database before each test and each requirement module, and compares mutant failures with that arm's original-service failures. Invalid-on-original requirements count as zero kills. Empty outputs and outputs with a statically estimated sleep duration of at least 60 seconds are invalid under the scorer timeout. The environment pins are in [`requirements-raitg-study.txt`](../../evaluation/requirements-raitg-study.txt). Per-arm mutant records are `scores-*.json`; paired per-requirement outcomes are in [`per-requirement-metrics.csv`](per-requirement-metrics.csv), with bootstrap output in [`analysis.json`](analysis.json). Re-run without inference by invoking the runner's `score` mode and then `evaluation/analyze_raitg_reqtest_comparison.py`.

## Interpretation limits

- The 40-case Task Manager corpus is public and was previously used by RAITG; this is not a hidden holdout.
- The local same-model RAITG extension uses official RAITG prompts, deterministic verifier, and one repair, but it was not a reproduction of RAITG's original Claude model conditions.
- Scoring the published RAITG artifacts in the same harness was added after the primary outcomes were known; treat it as exploratory.
- One SUT, one model, and one generation per requirement cannot establish field-wide superiority, statistical generalization across model seeds, or priority over all existing software.
- Consequently, the defensible finding is that ReqTest is a functioning, budgeted evaluation tool and its traceable arm beat two specific same-model RAITG prompt runs on this sample. The results do not establish superiority over RAITG's published source-grounded artifacts or establish global originality.
