# RESTestBench cross-service evidence synthesis: GPT-OSS 20B

Updated 2026-10-11. This report synthesizes three already completed, service-specific comparisons from the public RESTestBench benchmark. It does not pool their samples into a confirmatory estimate: service samples, protocol versions, and the tested ReqTest workflow details differ. All Groq inference in these studies used `openai/gpt-oss-20b` at temperature 0. This is a software/evaluation report, not a manuscript.

## Service-level results

| Service and design | Requirements | Listed mutants | ReqTest contract: valid / kills | ReqTest traceable: valid / kills | Golden tests: valid / kills | Contract minus traceable paired mutation effect (95% bootstrap CI) |
|---|---:|---:|---:|---:|---:|---:|
| FastAPI, previously unscored census | 40 | 91 | 34/40; 70/91 | 37/40; 83/91 | 39/40; 88/91 | −8.75 pp [−20.00, +1.25] |
| NestJS RealWorld, stratified holdout | 18 | 39 | 5/18; 12/39 | 9/18; 16/39 | Not run | −22.22 pp [−50.00, +5.56] |
| TodoApp, full precise-requirement census | 14 | 22 | 12/14; 17/22 | 11/14; 16/22 | 14/14; 22/22 | +7.14 pp [−14.29, +28.57] |

“Valid” is generated-test pass rate on the unmodified reference implementation; kills use all listed mutants as denominator and invalid tests receive zero kills. Confidence intervals are requirement-cluster bootstrap intervals from the individual frozen protocols (10,000 resamples, seed 20261010). All three intervals include zero. Contract has lower valid-test pass rate than traceable on FastAPI and NestJS and a higher rate on TodoApp. Contract’s direction changes by service; the results do not support a stable advantage.

For the 54 common FastAPI + TodoApp requirements where golden tests were run, goldens achieved 53/54 valid passes and 110/113 mutant kills; contract achieved 46/54 and 87/113, and traceable achieved 48/54 and 99/113. This pooled count is descriptive only because it combines distinct service studies and protocol revisions. It nonetheless makes clear that ReqTest has not outperformed the available hand-written benchmark tests on these cases. No golden-test score is imputed for NestJS.

Recorded ReqTest generation costs were $0.048854475 contract / $0.044349 traceable for FastAPI, $0.025557075 / $0.0217722 for NestJS, and $0.012805725 / $0.011033325 for TodoApp. These costs are included in the project ledger and are not new charges.

## Limits and interpretation

The cross-service synthesis is descriptive. FastAPI is a post-hoc software revision on an unscored case census; NestJS is a fixed 18-case stratified sample; TodoApp is the precise-requirement census. Each service has one generation per method. Prompt versions and runtime/transport handling vary by frozen protocol. The TodoApp comparator reached the golden ceiling, so those results cannot establish a generative-method advantage there. The only supported conclusions are that the ReqTest adapter runs across these public services and that the contract workflow has service-dependent outcomes. Neither superiority nor global originality is established.

## Reproduction artifacts

- FastAPI protocol and [summary JSON](restestbench-fastapi-unscored-40-summary.json): [`evaluation/RESTESTBENCH_FASTAPI_UNSCORED_CENSUS_PROTOCOL.md`](../../evaluation/RESTESTBENCH_FASTAPI_UNSCORED_CENSUS_PROTOCOL.md)
- NestJS protocol and [summary JSON](restestbench-nestjs-holdout-18-summary.json): [`evaluation/RESTESTBENCH_NESTJS_HOLDOUT_PROTOCOL.md`](../../evaluation/RESTESTBENCH_NESTJS_HOLDOUT_PROTOCOL.md)
- TodoApp protocol and [summary JSON](restestbench-todoapp-comparison-14-summary.json): [`evaluation/RESTESTBENCH_TODOAPP_PROTOCOL.md`](../../evaluation/RESTESTBENCH_TODOAPP_PROTOCOL.md)
- Paired bootstrap analysis: [`evaluation/summarize_restestbench_expanded.py`](../../evaluation/summarize_restestbench_expanded.py)
