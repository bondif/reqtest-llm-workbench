# Supplementary diagnostic evidence

This folder adds post hoc analyses to the frozen primary results at public commit 2b45e24adce0d9b00756ae10431a35a9336d2fcf. The primary score and generated suites are unchanged.

## Reproduce without further inference

Install Python 3.13 and, for the statistical model and figure renderer, the optional versions in evaluation/requirements-analysis.txt. From the repository root:

~~~bash
python evaluation/prospective/verify_artifacts.py --out results/prospective-diagnostic --check
python evaluation/prospective/verify_artifacts.py --out results/supplementary-evidence --check
python evaluation/audit_legacy_diagnostics.py --check
python evaluation/build_evidence_matrix.py --check
python evaluation/prospective/cluster_sensitivity.py --parent results/prospective-diagnostic --out results/supplementary-evidence
python evaluation/prospective/analyze_per_test_sensitivity.py --parent results/prospective-diagnostic --replay results/supplementary-evidence/per-test-replay --out results/supplementary-evidence/per-test-summary.json
python evaluation/analyze_legacy_audit_agreement.py --out results/supplementary-evidence/audit-validation
python evaluation/rebuild_paper_artifacts.py --out results/supplementary-evidence/paper-artifacts
~~~

The [extension analysis](../extensions/README.md) supplies the paired and factorial data. Table I compares published protocols qualitatively. Table II specifies the gate rules. Run candidate_limits.py as described in the [candidate guide](../candidate-analysis/README.md) for the model breakdown. The regeneration command writes numerical rows for Tables III through VIII and four supporting tables.

| Table | Input under results |
| --- | --- |
| III | legacy-diagnostic-audit.json |
| IV | extensions/analysis.json, ordered decisions on the original suites |
| V | candidate-analysis/summary.json, model totals, inspection counts, expected detections, thresholds per service and all 32 intent omissions under three criteria |
| VI | extensions/analysis.json for function counts and paired prompt contrasts, scoring-sensitivity/summary.json for service totals and candidate-analysis/summary.json for Qwen counts |
| VII | extensions/analysis.json, controlled fixture experiment |
| VIII | supplementary-evidence/cluster-sensitivity.json, eight original strict score sign flips, Holm adjustment and omission analysis |
| S1 and S2 | raitg-four-service-comparison/analysis.json and raitg-four-service-120b/analysis.json |
| S3 | req2test-expanded-summary.json, paired Java and PHP comparisons |
| S4 | prospective-diagnostic/summary.json and extensions/analysis.json, original and matched cells by model and wording |

The cluster_sensitivity.py command above regenerates the Table VIII inputs. Figure 1 describes the protocol. Figure 2 uses the original transition counts with percentages conditional on each parent and a final score over all planned pairs. To regenerate the figures, download the pinned Mermaid JS asset and use a local Chromium/Chrome executable:

~~~bash
curl -L https://cdn.jsdelivr.net/npm/mermaid@11.12.2/dist/mermaid.min.js -o mermaid.min.js
python evaluation/render_paper_figures.py --mermaid-js mermaid.min.js --browser "/path/to/chrome" results/supplementary-evidence/paper-artifacts/reqtest-diagnostic-workflow.mmd results/supplementary-evidence/paper-artifacts/reqtest-diagnostic-results.mmd
~~~

The renderer verifies the JS hash d0830a6c05546e9edb8fe20a8f545f3e0dc7c4c3134d584bad9c13a99d7a71e0. On Windows use the absolute Chrome executable path, for example C:/Program Files/Google/Chrome/Application/chrome.exe. Browser/platform/font differences can alter pixels even when the generated diagram source is identical.

## Exact paired sensitivity

The cluster script averages repeated suite scores within each intent and contrast, then enumerates all 256 sign assignments for the eight intent differences under a conditional sign-exchangeability null. All six prompt-pair tests and model and wording contrasts form the eight-test exploratory Holm family. It also enumerates 16 assignments for the four-intent follow-up and recomputes the equal-service estimand when each intent is removed. The REML linear mixed effects sensitivity includes fixed wording, prompt and model effects plus a service random intercept and a nested intent random intercept. Two service levels, discrete outcomes and four intents per service limit statistical interpretation. The original bootstrap intervals are preserved as descriptive summaries.

## Matched test-level replay

The new node-level runner uses the original pinned Docker image specification, with fresh service processes, the archived generation text and the same restricted execution environment. It captures matched test node IDs, assertion-site lines per call, pytest phases and actual assertion exception types. A test node qualifies when its reference setup, call and teardown pass without expected failure and it reaches a recognized assertion site. Credit a mutant only when a qualifying node fails by an assertion exception in its mutant call. Suites execute as a whole to preserve the original context and order; test isolation is not assumed. This is a post hoc sensitivity, not an alteration of the frozen primary metric.

~~~bash
docker build -t reqtest-prospective:local -f evaluation/prospective/Dockerfile.locked evaluation/prospective
python evaluation/prospective/per_test_sensitivity.py --generations results/prospective-diagnostic/generations --out results/new-node-replay --workers 4
python evaluation/prospective/analyze_per_test_sensitivity.py --parent results/prospective-diagnostic --replay results/new-node-replay --out results/new-node-summary.json
~~~

245 strict-pass suites retained their 473 detections; 32 strict-fail suites had eligible test nodes and 22 of them contributed 31 additional detections. The resulting score is 504/768 = 65.625%, keeping the same denominator.

## Legacy classifier consistency

The 80-record packet was formed by two separate simple random samples (seed 47219): 40 of 330 generated reference suites and 40 of 519 originally credited mutant cases. The packet, classifier key, empty human labels template, exact automated prompt and schedule, raw model replies and pairwise agreement results are retained under audit-validation. Two Groq models (GPT-OSS 20B and 120B) each made one independent JSON classification request per item on December 23, 2026. The 20B model had one invalid null credit label, retained and left unevaluated. The agreement summary includes all disagreements. The observed agreements describe automated operational consistency and are not estimates of independent human accuracy or oracle correctness. No human annotations have been collected.

The distributed packet uses relative paths in terminal logs. Its digest is recorded in sampling.json. The original automated plan and response digests still identify the inputs sent to the models. The [original packet](https://github.com/bondif/reqtest-llm-workbench/blob/99e97fbe00d36091cc9aa121263f43a876aadcc5/results/supplementary-evidence/audit-validation/packet.json) is available for checking those digests.

Rebuild the packet with:

~~~bash
python evaluation/prepare_legacy_audit_sample.py --out results/new-audit-packet
~~~

If intentionally making new Groq inference calls, the separate automated_audit_classification.py runner uses the specified packet and an isolated capped ledger. To review manually, provide packet.json and labels-template.csv to each annotator, withholding classifier-key.json and all automated outputs until ratings are collected. Public packaging allows reproducibility but cannot guarantee that reviewers do not consult the labels. The prospective 128-suite unscored semantic review packet is separately available in results/prospective-diagnostic/review-packet.csv.

## Req2Test sampling

The exact Parquet file is published at Hugging Face revision ba004b626d9e4e510faa4bf6d05a178b6837d84f, with LFS SHA-256 62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81. Download and reproduce the held-out identities:

~~~bash
curl -L https://huggingface.co/datasets/centertest/req2test/resolve/ba004b626d9e4e510faa4bf6d05a178b6837d84f/DataSet.parquet -o req2test.parquet
python -m pip install pyarrow==26.0.0
python evaluation/verify_req2test_sampling.py --dataset req2test.parquet --out results/supplementary-evidence/req2test-sampling.json
~~~

The verified sampled identities and ordering match all eight archived Java/PHP, 20B/120B and traceable/RAG runs. All 200 evaluation IDs and the two 2,000-ID training reservoirs are included, together with the split counts and dataset hash.
