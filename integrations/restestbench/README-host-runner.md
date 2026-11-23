# Run the RESTestBench FastAPI service on WSL without Docker

This fallback keeps the pinned RESTestBench requirement data, service source,
OpenAPI, mutation operator, test executor, and score calculation. It replaces
only the Docker-managed PostgreSQL/backend lifecycle with a local PostgreSQL
server and the same FastAPI source running under Uvicorn. Report this as a
host-run execution of RESTestBench, not as a pristine Docker deployment.

## Prepare Debian in WSL

Install PostgreSQL 15 or another compatible local PostgreSQL server, start it,
and create the `app` database with UTF-8 encoding. Create the benchmark's
configured database role, and set `POSTGRES_SERVER=localhost` plus the matching
connection fields in `services/fastapi/working/.env`. Keep that file local.

From `services/fastapi/working/backend`, create a Python 3.11 virtual environment
and synchronize the checked-in `uv.lock` (the tested setup used
`UV_PROJECT_ENVIRONMENT=/tmp/reqtest-fastapi-venv uv sync --frozen --no-dev`).
The helper defaults to that virtual-environment path; override it with
`REQTEST_FASTAPI_VENV` if needed.

Copy `host_fastapi_service.sh` to the RESTestBench checkout at
`services/fastapi/host_fastapi_service.sh`. Replace that checkout's
`services/fastapi/start.sh`, `reset.sh`, and `stop.sh` with wrappers that invoke
the helper with `start`, `reset`, and `stop`, respectively. The helper keeps
the service on port 8000, resets PostgreSQL and recreates initial data before
each execution, and restarts the backend after source mutations so tests run
against the mutated code.

Then run the frozen command from
[`APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md`](../../evaluation/APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md).
Confirm `http://localhost:8000/docs` responds before enabling any generation.
The adapter also performs this health check before constructing its inference
client, and the normal ReqTest project budget guard remains active. When the
adapter is copied into RESTestBench's `tools/` directory, set
`REQTEST_PROJECT_ROOT` to the ReqTest checkout and add that checkout to
`PYTHONPATH` so it can locate the pinned APITestGenie prompt source and ReqTest
package.

Run the source-delivery check from the ReqTest checkout before generation:

```powershell
python integrations/restestbench/verify_host_fastapi_mutation.py data/cache/RESTestBench
```

## Scope and validation

This path is useful when Docker Desktop's Linux engine cannot start. It does
not validate Docker image construction or the Docker-specific service setup.
Before scoring, verify that both original and mutated source revisions reach
the running server (the helper restarts Uvicorn on every benchmark reset),
and require the same 40 requirements, 91 mutants, and benchmark output checks
as in the frozen protocol. Preserve setup logs and identify the host-run path
in any report.

The host-run path was validated against the saved 40-case golden RESTestBench
run on 2026-10-12. It generated all 40 suites, executed 128 cases, and produced
39/40 valid-suite passes, 88/91 mutant kills, and 3 skipped mutants. Every
per-requirement valid pass and mutant kill/survival set matched the saved golden
run. The one valid-suite failure is requirement 15, whose golden test depends
on Mailcatcher; both host-run and saved golden result therefore report 39/40.
The fail-closed output checker passed. Raw artifacts are in
`results/restestbench-fastapi-unscored-40/golden-host-validation/fastapi/`.
This confirms score-path reproducibility for the checked-in benchmark data; it
does not establish superiority of a generated-test method.
