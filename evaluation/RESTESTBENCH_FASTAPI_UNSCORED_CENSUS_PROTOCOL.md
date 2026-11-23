# RESTestBench FastAPI previously-unscored requirement census protocol

Date: 2026-10-10. This evaluation uses every precise RESTestBench FastAPI requirement not previously scored in this project. The benchmark contains 63 requirements; prior project runs covered IDs listed in `results/restestbench-fastapi-unscored-sample-40.json`, leaving a fixed 40-case census. Each exact input, golden-test hash, mutant count, specification hash, and benchmark revision is recorded in that manifest before new inference.

## Conditions and versions

Compare `reqtest_contract20`, `reqtest_traceable20`, and RESTestBench `golden_tests` on all same 40 requirements. ReqTest uses Groq `openai/gpt-oss-20b`, temperature zero, with RESTestBench's official generator, executor, and evaluator. Execution timeout is 60 seconds. The contract arm uses relevant OpenAPI operation retrieval, effective server-prefix composition, contract lint, and at most one static-feedback repair. This source version also preserves path parameters and documented 4xx responses in the retrieved context and checks a documented path/body ID-mismatch constraint. Traceable is unchanged and has no OpenAPI linter or static repair. Golden tests are the benchmark's hand-authored reference tests. On Windows, the patch in `integrations/restestbench/restestbench-windows-loopback.patch` normalizes only local loopback transport in the benchmark service manager and copied golden source; test assertions and service behavior remain the same.

This is a post-hoc software revision evaluated on previously unscored requirements. Its sample is untouched by the feature diagnosis, but the feature hypotheses were developed from earlier service results. Preserve all inference-format failures and failed-valid tests in denominators. Generate once per requirement per method.

## Outcomes

Primary comparison: requirement-clustered mutation rate over all listed mutants, with zero kills for tests that fail on the valid implementation. The contract workflow meets its narrow superiority criterion versus traceable only if the paired 95% bootstrap interval (10,000 resamples, seed 20261010) is above zero and valid-service pass rate is not lower. Separately report the corresponding comparison with golden tests, which are not an LLM prompt control and may be stronger. Report valid-service pass rates, attempted/skipped mutants, conditional mutation score, inference cost, repair/lint records, file hashes, and per-requirement results. This is a single-service, single-model, single-generation evaluation; do not generalize beyond it.
