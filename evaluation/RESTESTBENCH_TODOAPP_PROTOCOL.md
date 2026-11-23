# RESTestBench TodoApp full-service comparison protocol

Date: 2026-10-10. This cross-framework study evaluates inference-only ReqTest strategies on every precise requirement in the public RESTestBench TodoApp service. The sample is a census of all 14 requirements, not a selected subset. All requirement and golden-test hashes, mutant counts, spec hash, and benchmark commit are frozen in `results/restestbench-todoapp-sample-14.json` before ReqTest inference.

## Conditions

Compare `reqtest_contract20`, `reqtest_traceable20`, and RESTestBench's hand-authored `golden_tests`. ReqTest arms use Groq `openai/gpt-oss-20b`, temperature 0, and the benchmark's official generation, execution, and evaluation phases. The benchmark's test timeout is 60 seconds. Contract uses the OpenAPI path/schema context and static lint with at most one repair; traceable receives the same service requirement and full API specification without the contract workflow. Golden tests are copied from the public benchmark. On Windows, the local benchmark patch rewrites only `http://localhost` to equivalent IPv4 loopback in the copied baseline tests so host name resolution does not cause false timeouts; the patch and its two modified files are recorded. The RESTestBench service manager similarly uses IPv4 loopback for Windows health probes. These transport adjustments do not alter routes, test assertions, or application code.

## Outcomes and analysis

Primary outcome: requirement-specific mutation kills over all listed mutants; tests failing on the valid service receive zero kills. Also report valid-service pass rate, attempted/skipped mutants, inference cost, lint/repair findings, test durations, and per-requirement results. Treat this as one service and one generation per requirement; no inferential generalization beyond this census. Compare exact paired cases and use a 10,000-resample requirement-cluster percentile bootstrap, seed 20261010, for the contract-minus-traceable difference. The benchmark's aggregate `Valid` label is also reported by its own evaluator but is distinct from requirement-level valid-service pass rate.

## Operational check

RESTestBench's TodoApp service is a .NET 9 / SQLite API. A golden-test diagnostic first timed out against the valid app when using `localhost`; after the Windows-only IPv4 transport patch, requirement 1 passed and killed both listed mutants. This protocol therefore fixes the equivalent transport normalization before the full comparison rather than treating the timeout as test quality.
