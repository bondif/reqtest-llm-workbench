# RESTestBench NestJS server-prefix correction holdout protocol

Date: 2026-10-10. This is a post-hoc corrective evaluation derived from failure diagnosis on the prior 18-requirement holdout; it is not an independent preregistered replication and its small sample cannot establish general superiority.

## Hypothesis and intervention

Prior generated tests exposed a concrete URL-construction defect: the RESTestBench runner passed the NestJS host root while OpenAPI declared `/api` as its server prefix. Contract tests built requests against `/users` instead of `/api/users`, yielding 404. The prior static checker compared request paths with OpenAPI operation paths but failed to combine the OpenAPI server prefix with the generated base URL.

The intervention makes the `contract` strategy combine the runner's reachable host/port with the OpenAPI server path, supplies that effective base URL to the model, and checks the effective request path in static linting. The `traceable` strategy is unchanged. This evaluates the correction package, not the individual code and prompt elements.

## Fixed evaluation set and conditions

Use every previously unscored precise NestJS RealWorld requirement remaining in the public RESTestBench checkout: IDs 12, 16, 24, and 27. Exact inputs, listed-mutant counts, source hashes, and exclusions are in `results/restestbench-nestjs-prefix-correction-sample-4.json`. Do not omit a case based on generation or execution results.

Compare corrected `reqtest_contract20` with unchanged `reqtest_traceable20`; both use Groq `openai/gpt-oss-20b`, temperature 0, RESTestBench official generator/executor/evaluator, and a 60-second test timeout. The same service instance, reset and mutation rules apply to both arms. Generate once per requirement per arm.

## Outcomes

Primary: mutants killed divided by all listed mutants, with zero kills when the test fails on the valid implementation. Secondary: valid-service pass rate, attempted and skipped mutants, conditional mutation score, inference spend, generation errors, and paired requirement-cluster bootstrap interval (10,000 resamples, seed 20261010). Report raw records and hashes. Treat the four-case paired result as diagnostic confirmation only; do not promote it to evidence of field-wide superiority. A favorable result would motivate a larger, prospectively fixed cross-service evaluation.
