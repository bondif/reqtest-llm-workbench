# Second-service execution confirmation: FastAPI-restful

## Results

This post-hoc extension evaluates every 40 `fastapi-restful` requirement and all 46 frozen RAITG v5 SUT2 mutants. ReqTest generated the traceable and OpenAPI-contract arms using Groq GPT-OSS 20B. RAITG was evaluated using both (a) its official prompts/verifier generated on the same GPT-OSS 20B model and (b) its published Claude Sonnet 4.6 artifacts, rescored in the same local harness.

| Arm | Valid on original | Mutants killed | Named requirement–mutant score (mean over all 40 requirements) |
|---|---:|---:|---:|
| ReqTest traceable | 5/40 | 1/46 | 0.00% |
| ReqTest OpenAPI contract | 12/40 | 10/46 | 0.71% |
| RAITG same-model requirement-only | 0/40 | 1/46 | 0.00% |
| RAITG same-model source-grounded | 0/40 | 1/46 | 0.00% |
| RAITG published requirement-only | 5/40 | 1/46 | 0.00% |
| RAITG published source-grounded | 9/40 | 11/46 | 0.60% |

`SUT2-M0040` was counted as a system-level kill in all six arms because the mutated service caused a new pytest process failure without a failing test node. It cannot be assigned to a specific requirement, so it is omitted from the requirement-cluster score. The other 45 mutants were scored without execution errors. The ReqTest contract arm killed nine named mutants plus this one unassigned system-level mutant; published RAITG source-grounded killed ten named mutants plus the same system-level mutant.

The paired requirement-cluster bootstrap (10,000 resamples; seed 20261010) found ReqTest contract minus same-model RAITG source-grounded at **+0.71 percentage points** (95% CI **0 to +1.79 pp**) for named requirement–mutant score. Validity differed by **+30 pp** (CI **+17.5 to +45 pp**). Against published RAITG source-grounded, contract differed by **+0.11 pp** (CI **−0.98 to +1.36 pp**) with **+7.5 pp** validity difference (CI **−5 to +20 pp**); this comparison is inconclusive. Traceable minus same-model requirement-only was **0 pp** in named score and **+12.5 pp** in validity (CI **+2.5 to +25 pp**). Traceable minus published source-grounded was **−0.60 pp** (CI **−1.30 to −0.05 pp**) with **−10 pp** validity difference (CI **−22.5 to 0 pp**). These estimates concern this public, previously used benchmark sample; they do not establish field-wide superiority or global originality.

## Protocol and reproduction

The sample, harness, and scoring decisions were frozen in [`FASTAPI_RESTFUL_CONFIRMATORY_PROTOCOL.md`](../../evaluation/FASTAPI_RESTFUL_CONFIRMATORY_PROTOCOL.md) before ReqTest inference. The dataset, mutant, source, and OpenAPI hashes are in [`sample-manifest.json`](sample-manifest.json). Per-mutant results, generated tests, generation audits, package environment, and per-requirement metrics are included alongside this report. The analysis is in [`analysis.json`](analysis.json).

The external RAITG v5 corpus and services are not redistributed by ReqTest. To reproduce from a clean checkout, clone RAITG and check out commit `aede3cdff9f1050b428610fa3f4ee82c4870c709` into `data/cache/TestCaseGen_Research`, then install [`requirements-raitg-four-apps.txt`](../../evaluation/requirements-raitg-four-apps.txt) into a dedicated environment. These dependency pins include legacy Flask/Werkzeug compatibility for the benchmark services.

```powershell
git clone https://github.com/javvadivijayprasad/TestCaseGen_Research data/cache/TestCaseGen_Research
git -C data/cache/TestCaseGen_Research checkout aede3cdff9f1050b428610fa3f4ee82c4870c709
python -m pip install -r evaluation/requirements-raitg-four-apps.txt
python evaluation/prepare_raitg_four_app_harness.py
python evaluation/smoke_raitg_four_apps.py
python evaluation/run_fastapi_restful_confirmation.py generate
python evaluation/run_fastapi_restful_same_model_raitg.py
python evaluation/run_fastapi_restful_confirmation.py score
python evaluation/analyze_fastapi_restful_confirmation.py
python evaluation/analyze_raitg_cross_service.py
```

The smoke suite covers all four RAITG services (172 requirements, 293 mutants available in the source corpus); this confirmatory inference/scoring run covers FastAPI-restful only. The same-model RAITG runs use the official release prompts, JSON parser, verifier, and at most one repair; the completion-limit correction is documented in [Amendment 2](../../evaluation/FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_2.md). Generated tests run individually on the pristine service; only tests that pass there contribute to mutant scoring. Public RAITG artifacts are normalized through the release's mechanical Markdown-fence and top-level-call cleanup before execution. No source test was manually edited. The scorer has a UTF-8 write adaptation for the original RAITG mutant runner so Windows can execute its frozen source mutations faithfully. The cross-service comparison with the 40-case Task Manager run is in [`results/raitg-cross-service-comparison/REPORT.md`](../raitg-cross-service-comparison/REPORT.md).

## Cost and interpretation

The two ReqTest arms cost **$0.07417035** and the same-model RAITG follow-up (including its superseded first attempt) cost **$0.34576095** of Groq inference. The shared project ledger is authoritative for the current cumulative amount. No key or raw reasoning text is stored in the same-model generation logs.

This service-specific extension supports ReqTest's ability to run on a second API. On the exact same-model RAITG run, the contract arm had 12/40 valid tests versus 0/40 for RAITG source-grounded; across both services, the stratified paired differences favored ReqTest over these RAITG GPT-OSS arms. Published Claude-based RAITG source-grounded results remain competitive: the two-service score interval includes zero. The evidence supports a narrow empirical advantage against the matched same-model pipeline, not superiority over the published system as a whole. It cannot prove global originality; see the related-work overlap audit for that separate limitation.
