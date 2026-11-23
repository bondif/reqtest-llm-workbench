# Expanded RESTestBench protocol amendment 1

Date: 2026-10-10, before the complete paired comparison. The original protocol and selected 18 IDs remain unchanged.

A contract-only execution pilot was started before the full paired run. It generated all 18 contract tests (provider cost recorded separately) and began execution, but was stopped before a complete arm or any paired summary. The console showed the first requirement passing on the valid implementation and failing on three mutants; a later requirement failed on the valid implementation. These partial observations are not scored or used as confirmation. The incomplete files are retained under `results/restestbench-expanded-18/` and are excluded from analysis.

During that run, a host diagnostic measured `http://localhost:8000/docs` at approximately 8 seconds (the diagnostic timeout) while `http://127.0.0.1:8000/docs` returned in approximately 0.02 seconds. This Windows/Docker loopback behavior can stall generated HTTP tests and confound execution outcomes. The ReqTest RESTestBench adapter is amended to normalize a runner-supplied `localhost` base URL to IPv4 `127.0.0.1`, including the runtime OpenAPI fetch and the selected OpenAPI server URLs passed to generation/linting. This normalization is applied identically to contract and traceable arms; the declared route paths, schemas, requirement text, sample IDs, model, temperature, scoring, and timeout remain unchanged.

The paired run is moved to a new output directory and uses the amended adapter. The normalized endpoint is a transport-equivalent loopback address. Because partial outcomes were observed before amendment, present the final comparison as an amended exploratory extension, not as an untouched preregistered confirmation.
