# RESTestBench evaluation amendment 2: NestJS holdout diagnostics

Date: 2026-10-10. This amendment records execution and analysis diagnostics observed in the frozen 18-requirement paired NestJS holdout. It does not change the frozen requirements, conditions, endpoints, primary outcomes, or interpretation rule in `RESTESTBENCH_NESTJS_HOLDOUT_PROTOCOL.md`.

## Benchmark health-probe behavior

The RESTestBench NestJS service manager repeatedly reported that the service did not become healthy within 30 seconds while generating tests. The service answered directly at `http://127.0.0.1:3000/api/tags` in about 0.06 seconds, while the equivalent `localhost` probe stalled until its timeout in this Windows environment. The ReqTest adapter normalizes service URLs from `localhost` to `127.0.0.1` for generated tests and OpenAPI discovery, but the upstream service manager's independent health probe still uses `localhost`. Both strategy arms were run in the same invocation with the same adapter and benchmark configuration. The warning is retained as a runner/environment limitation; it did not prevent either arm from generating its tests or completing execution and evaluation.

The contract arm completed 18 generations in approximately $0.02556 and traceable completed 18 in approximately $0.02177. Each arm had one inference attempt that did not produce a usable pytest file after the runner's one repair attempt; the official adapter inserted an empty test file and continued. These cases remain in the denominator and correctly failed the valid-service guard. No case was silently removed or rerun after inspecting its outcome.

## Outcome and interpretation

The post-run analyzer `evaluation/summarize_restestbench_expanded.py` emitted the paired report `results/restestbench-nestjs-holdout-18-summary.json`. Contract passed 5/18 valid implementations and killed 12/39 listed mutants; traceable passed 9/18 and killed 16/39. All attempted mutants were killed, so conditional mutation score was 12/12 versus 16/16; these conditional figures do not replace the all-listed primary denominator. The equal-weight requirement-cluster difference (contract minus traceable) was −0.222, with fixed-seed 10,000-resample percentile interval [−0.500, 0.056]. The pooled score difference over listed mutants was −10.3 percentage points. The predeclared criterion required a positive paired interval and preserved or improved valid-pass rate; neither condition was met. Thus the holdout supplies no evidence for contract-strategy superiority.

The benchmark's own terminal summary labels the overall `Valid` metric using its mutant denominator (12/39 = 30.8%; 16/39 = 41.0%). The paired analyzer separately reports the count of requirements whose generated test passed the valid implementation (5/18; 9/18). The latter is the proper valid-service pass rate. This distinction is documented to prevent conflating the terminal aggregate with requirement-level validity.
