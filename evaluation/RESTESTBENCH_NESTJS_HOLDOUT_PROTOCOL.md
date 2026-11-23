# RESTestBench NestJS holdout protocol

Date: 2026-10-10. This is a prospective cross-service extension after earlier FastAPI and six-item NestJS comparisons. It is intended to test transfer of the ReqTest contract workflow against the paired traceable strategy, not to validate the method in general.

## Sample

Use the 18 exact IDs recorded in `results/restestbench-nestjs-holdout-sample-18.json`. Frame: public RESTestBench `nestjs-realworld` precise requirements with IDs not previously scored in this project. Exclude IDs 1, 3, 9, 10, 13, 23, and 25 because earlier pilots include those cases. Stratify by listed mutant count (exactly one, exactly two, three or more); choose 4, 8, and 6 respectively without replacement from numerically sorted IDs, using Python `random.Random(20261010)`. The exact inputs, per-case mutant counts, source hashes, dataset commit, and protocol hash are frozen in the sample manifest. The upstream README says 26 requirements, while the checked-out data contains files for IDs 1–29; this study uses its explicit eligible-file frame and the fixed manifest, not a reconstructed claim about intended dataset size.

## Conditions

Compare `reqtest_contract20` with `reqtest_traceable20`, both Groq `openai/gpt-oss-20b`, temperature 0, RESTestBench official generator/executor/evaluator, precise requirement text, and a 60-second generated-test execution timeout. Both arms run sequentially in the same tool invocation and receive the same service environment and localhost-to-IPv4 transport normalization. The contract arm uses relevant OpenAPI retrieval, operation-security context, static lint, and at most one repair. This comparison evaluates the workflow bundle; it does not isolate each component.

## Outcomes

Primary outcome: mutation score over all listed mutations, assigning zero kills where a generated test fails on the valid service; report valid-service pass rate and attempted/skipped mutants separately. Report paired per-requirement differences and a 10,000-resample requirement-cluster bootstrap percentile interval using fixed analysis seed 20261010. Also report inference cost, repair and lint counts, source/spec hashes, timeouts, and live/cached OpenAPI provenance. The single service, small sample, and use of one generation per requirement limit inference.

Evidence for a narrow workflow advantage requires a higher paired mutation score while valid-service pass rate is preserved or improved, with the paired 95% bootstrap interval above zero. Otherwise report parity, disadvantage, or trade-off. This evaluation cannot establish broad originality; use the overlap audit for the current literature boundary.
