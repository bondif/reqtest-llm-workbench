# Reproducibility map

The saved reports below can be inspected without an API key. Repeating model generation requires the original public dataset or benchmark, the recorded software revision and prompt, and an inference endpoint. Model outputs can vary even when temperature is zero. The protocols distinguish frozen designs, corrections, and post hoc analyses.

The cross study synthesis is in [`results/evidence-analysis.md`](results/evidence-analysis.md), with [machine readable values](results/evidence-matrix.json) and a [rebuild script](evaluation/build_evidence_matrix.py). Run `python evaluation/build_evidence_matrix.py --check` to verify the matrix against saved input hashes without model inference.

## Paths in archived results

The distributed logs use a period for the original workspace root. The saved RAITG harnesses resolve their service paths relative to the results directory. Checksums for the distributed copies reflect these path changes. The [original snapshot](https://github.com/bondif/reqtest-llm-workbench/tree/99e97fbe00d36091cc9aa121263f43a876aadcc5) retains the exact files used for execution and automated classification. Use that snapshot when comparing original prompt hashes.

## Candidate limits and model contrasts

The [candidate analysis](results/candidate-analysis/README.md) reconstructs Table V, the Qwen panel of Table VI, model mixture boundaries, repeated source counts and the evidence for each of the 47 additional detections. The three inspection curves keep the original eligible pool fixed and differ only in which detecting tests qualify. The third panel of Table 5 uses `business.threshold_sensitivity` in [summary.json](results/candidate-analysis/summary.json). It records exact comparisons before rounding, each service separately and all 32 paired omissions with equal service weights. The second panel of Table 6 gives Qwen file and test counts. Run from this directory without credentials.

~~~bash
python evaluation/prospective/candidate_limits.py --out results/candidate-analysis
python evaluation/prospective/verify_artifacts.py --out results/candidate-analysis --check
~~~

## Scoring by service and isolated replay

The [scoring sensitivity archive](results/scoring-sensitivity/README.md) covers the third panel of Table 6 with service totals, the joint bootstrap, intent omission, the T4 wording breakdown and fresh service checks of additional detections. Run the following without inference.

~~~bash
python evaluation/prospective/scoring_sensitivity.py --out results/scoring-sensitivity/summary.json
python evaluation/prospective/verify_artifacts.py --out results/scoring-sensitivity --check
~~~

## Supplementary evidence verification

The original evidence releases e7a060b and 2b45e24 were checked from a fresh public HTTPS clone on 2026-12-23 under Python 3.13.14. The prospective manifest verified 879 files, the legacy audit and cross-study matrix rebuilt, and 114 tests passed with 6 upstream-dependent skips.

The [supplementary evidence guide](results/supplementary-evidence/README.md) records the exact regeneration commands for numerical Tables III–VIII and Figures 1 and 2, the clustered sign-flip and mixed-effects sensitivity analysis, per-test gating replay, independent automated Groq audit checks, and verification of the original Req2Test held-out identities. The additional revision manifest is verified by python evaluation/prospective/verify_artifacts.py --out results/supplementary-evidence --check.

Run `python evaluation/rebuild_paper_artifacts.py --out results/paper-artifacts` to regenerate the numerical rows of Tables III–VIII, the four supplemental tables and both Mermaid sources. Table I is a qualitative comparison of the cited protocols. Table II specifies reference decisions for example pytest outcomes. Table VIII uses the cluster analysis rebuilt by `python evaluation/prospective/cluster_sensitivity.py --parent results/prospective-diagnostic --out results/supplementary-evidence`. The guide specifies the archived inputs to each table and the separate PNG rendering command.

## Scoring and stateful API extensions

Use the [extension guide](results/extensions/README.md) for input identities, paired contrasts, the 96 call fixture factorial, the Qwen stateful API comparison, the message field probe, and the audit of RAITG extraction and harness differences. The earlier Task Manager scorer ran grouped collection, so its unflagged outcomes cannot be interpreted as individual passes. Rebuild the comparisons and verify the complete extension archive offline with the following commands.

~~~bash
python evaluation/prospective/extension_analysis.py --out results/extensions/analysis.json
python evaluation/prospective/verify_artifacts.py --out results/extensions --check
~~~

## Integrated diagnostic evidence

- [Frozen prospective design and replay guide](evaluation/prospective/README.md), [primary analysis](results/prospective-diagnostic/summary.json), [per-suite scores](results/prospective-diagnostic/scores.csv) and [frozen schedule](results/prospective-diagnostic/frozen-plan.json).
- [Legacy diagnostic audit](results/legacy-diagnostic-audit.json), covering 330 generated suites plus reference and selection replays. Rebuild with python evaluation/audit_legacy_diagnostics.py --check.
- The prospective scoring script verifies prompt and source linkage for all 384 planned calls and applies the frozen primary metric. Run python evaluation/prospective/analyze.py --out results/prospective-diagnostic without inference.
- The results/prospective-diagnostic/review-packet.csv is available for independent assessment. It contains no completed ratings.

| Study | Protocol and analysis | Saved outcomes |
| --- | --- | --- |
| RESTestBench FastAPI, 40 requirements | [`evaluation/RESTESTBENCH_FASTAPI_UNSCORED_CENSUS_PROTOCOL.md`](evaluation/RESTESTBENCH_FASTAPI_UNSCORED_CENSUS_PROTOCOL.md) | [`results/restestbench-fastapi-unscored-40-summary.json`](results/restestbench-fastapi-unscored-40-summary.json) and [`results/restestbench-fastapi-unscored-40/`](results/restestbench-fastapi-unscored-40/) |
| Adapted APITestGenie prompt, three runs on the same 40 cases | [`evaluation/APITESTGENIE_REPLICATE_AMENDMENT.md`](evaluation/APITESTGENIE_REPLICATE_AMENDMENT.md) | [`results/apitestgenie-prompt-fastapi-40-three-run-summary.md`](results/apitestgenie-prompt-fastapi-40-three-run-summary.md) and `results/apitestgenie-prompt-fastapi-40-host-v4`, `v5`, `v6` |
| RESTestBench three service synthesis | Service protocols under [`evaluation/`](evaluation/) | [`results/restestbench-three-service-synthesis.md`](results/restestbench-three-service-synthesis.md) and per service summaries |
| RAITG four service comparison, GPT-OSS 20B | [Protocol](evaluation/RAITG_REMAINING_APPS_PROTOCOL.md) | [Results and raw app directories](results/raitg-four-service-comparison/REPORT.md) |
| RAITG four service comparison, GPT-OSS 120B | [`evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md`](evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md) | [`results/raitg-four-service-120b/REPORT.md`](results/raitg-four-service-120b/REPORT.md) and per requirement files in the same directory |
| Req2Test structural comparison | [`evaluation/PROTOCOL.md`](evaluation/PROTOCOL.md) | [`results/req2test-expanded-summary.json`](results/req2test-expanded-summary.json) and saved Java/PHP run artifacts for GPT-OSS 20B and 120B |

The FastAPI paper table reports ReqTest traceability at 37/40 tests valid and 90.0% mean requirement level mutant detection, an adapted APITestGenie prompt at 33/40 and 80.0%, and human written reference tests at 39/40 and 97.5%. Independent adapted prompt repeats scored 80.0%, 90.0%, and 85.0%; their exploratory two stage interval for ReqTest minus prompt spans zero. The four service RAITG study found ReqTest below the published source grounded artifacts on its primary score. These results support a reproducible evaluation workflow, not general performance superiority.

The two tutorial service source revisions and their licenses are bundled for the prospective study. The repository omits the full 383 MB Req2Test corpus and local clones of other projects. The protocol files name the public source data and the recorded benchmark revisions. The synthetic UI fixture in `data/cache/` is unrelated to the published benchmark samples.

The adapted APITestGenie prompt adapter loads prompt constants from the authors' [public replication package](https://github.com/Andrepereira2001/ApiTestGenie/tree/9204e88ed3378a441b656b56686bd8c4c003889c). Place that pinned checkout at `integrations/apitestgenie/` before running its two source dependent tests or regenerating that comparison. The package is intentionally absent from this repository. Four RESTestBench executor integration tests likewise require an upstream checkout at `data/cache/RESTestBench/`; the remaining package tests run without either upstream checkout.
