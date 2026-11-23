# Current RESTestBench revision setup audit

Date: 2026-10-11. Inspected upstream RESTestBench commit: [`4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae`](https://github.com/casablancahotelsoftware/RESTestBench/tree/4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae). This was intended to verify the public benchmark setup and golden baseline before another ReqTest arm.

## Attempt and observed result

- Created an isolated Python 3.13 environment and installed the repository's documented requirements. No Groq/API inference occurred during setup.
- Invoked the official one-case FastAPI golden baseline: `python scripts/run_mutation_benchmark.py --tool golden_tests --service fastapi --requirements 1 --phase all --output results/reqtest-quality-extension-20261011/golden-baseline --timeout 180`.
- The runner attempted to build both the frontend and Playwright images, then Docker Desktop's backend stopped. The service never became healthy; the runner generated **zero tests** and printed “Skipping fastapi: no manifest”, yet returned exit code 0. This is not a scored golden result and is not included as evaluation evidence.
- Docker Desktop logs report `WSL_E_USER_VHD_ALREADY_ATTACHED` for `docker_data.vhdx` and instruct shutting down WSL to detach it. The host has an active Debian WSL distribution in addition to Docker Desktop. I terminated only the Docker internal distro, but Docker Desktop remains in `starting` state.
- The benchmark checkout, venv, and pulled image setup left the host disk nearly full. The isolated venv and temporary RESTifAI clone created during this task were removed; approximately 1.68 GB is free at audit time. Do not run `wsl --shutdown` without the user's approval because it would also terminate the active Debian distro and its processes.

## Implication

The current public benchmark revision could not be revalidated on this host. All earlier RESTestBench results remain tied to their recorded prior execution artifacts/protocols; this failed setup attempt neither confirms nor overturns them. Before further live Docker comparisons, resolve the Docker/WSL disk attachment and make the runner treat a missing result manifest as a failed exit status. No additional inference budget was consumed in this attempt.

## Dataset identity versus source drift

The new checkout is at the exact benchmark commit pinned by the earlier 40-case protocol. Comparing its data to that frozen sample manifest confirms the same 40 requirement-file hashes, 40 hand-authored golden-test hashes, and FastAPI OpenAPI-spec hash. This supports that the prior evaluation cases still refer to the same benchmark data. It does **not** prove exact reproduction from the current working source: in the saved benchmark cache, three of the 13 source-file hashes recorded by that protocol differ now (`reqtest/restestbench.py`, `scripts/run_mutation_benchmark.py`, and `src/executor.py`). On a clean upstream checkout, several ReqTest adapter files are also absent until copied in. The machine-readable check is [`restestbench-cached-snapshot-verification.json`](../results/restestbench-cached-snapshot-verification.json); it found 92/95 checks matching, with the three source drifts listed. The exact fresh-checkout comparison is [`restestbench-current-revision-verification.json`](../results/restestbench-current-revision-verification.json). Prior scores remain reportable with their original frozen hashes, but a new run must restore and hash its precise adapter and runner sources.

## Fail-closed validation added

ReqTest now includes [`integrations/restestbench/check_run.py`](../integrations/restestbench/check_run.py), a standard-library-only gate requiring nonempty generation, execution, and evaluation artifacts for every expected service. It accepted the saved complete 40-case golden run and rejected the failed current-revision attempt for missing all three artifacts. Four focused tests cover successful, missing, empty, and generation-only cases; the full ReqTest test suite now passes **59 tests**. This protects future evaluation reports from treating a skipped benchmark service as success, but it does not itself supply comparative-effectiveness evidence.

## Follow-up status check (2026-10-11)

The Docker Desktop CLI status was checked again after the setup attempt; it returned `Could not retrieve status. Is Docker Desktop running?` with exit code 1. The engine is therefore still unavailable for a fresh executable comparison on this host. No `wsl --shutdown` was run, so the active Debian distribution was not interrupted. The full ReqTest source suite was rerun after budget-gate hardening and passed **60 tests** in 4.24 seconds. No Groq inference was used; the shared budget ledger currently records **$6.168614025 / $20.00**. This confirms the software checks independently of the still-missing Docker comparison and does not upgrade the existing effectiveness or originality claims.

A follow-up `docker desktop start` moved Desktop to `starting`, but `docker info` then returned `Docker Desktop is unable to start`; the start CLI was canceled after it continued waiting. Windows command discovery found no Podman, nerdctl, containerd, or `ctr` runtime. Debian exposes only `/Docker/host/bin/docker`, the Docker Desktop integration shim; no independent `dockerd` or container runtime is installed. This rules out the available local runtime alternatives checked so far. The user has been asked whether `wsl --shutdown` may be used; no response has been received at this audit point.

A Windows-native service check also found no PostgreSQL Windows service, no `psql` executable, and no listeners on localhost ports 5432 or 8000. Together with the Debian check (no PostgreSQL/Redis/container engine), there is no currently installed host-native dependency stack for running the RESTestBench FastAPI service outside Docker.

Current capacity/status recheck (2026-10-11): Docker Desktop again returned `Could not retrieve status`; its engine pipe is absent. The C: volume had about 1.53 GB free. This is insufficient headroom for another large container image/runtime installation attempt, and the earlier low disk state remains relevant. The shared Groq ledger remained $6.168614025/$20.
