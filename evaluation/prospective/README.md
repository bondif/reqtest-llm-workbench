# Prospective diagnostic experiment

Read [the frozen protocol](protocol.md). The source applications, their original licenses and SHA-256 manifest are in this directory. The FastAPI example uses the MIT license; the Flask-RESTX example uses the BSD license. The RESTestBench baseline template is copied from its pinned upstream revision and its upstream GPL license is retained separately in RESTestBench-LICENSE. ReqTest's own code is MIT licensed.

The published result directory is `results/prospective-diagnostic`. It contains the reference calibration, frozen call schedule and full prompts, per-call output files (including extracted Python), per-suite execution evidence and a derived summary. The source application is reset for every execution. The Docker replay has no external network, runs unprivileged with a read-only root filesystem, and limits process count, memory and execution time. The generated code can still access its test process and the writable output mount; inspect untrusted suites before running on a host. No inference key is supplied to execution containers.

## Inspect and reproduce analysis

From repository root:

```bash
python evaluation/audit_legacy_diagnostics.py --check
python evaluation/prospective/analyze.py --out results/prospective-diagnostic
```

## Replay executable tests without inference

Install Docker. The direct package versions in the original build are in `requirements.txt`; the full installed Python dependency list is in `environment.lock`. `Dockerfile.locked` also pins the original base image digest. The original local execution image ID was `sha256:b4ef3b78478a3ea65721b2f53b953f996fdfeef9d0b3bd064912c5d8faf7c116`.

```bash
docker build -t reqtest-prospective:local -f evaluation/prospective/Dockerfile.locked evaluation/prospective
python evaluation/prospective/execute_docker.py --calibrate --out results/replay-calibration
python evaluation/prospective/execute_docker.py --generations results/prospective-diagnostic/generations --out results/replay-executions --workers 4
```

The output mount may need write permission for UID 65534 on Linux. Use a fresh output directory. The runner never overwrites completed per-suite records. The package has no Docker dependency for offline diagnostics.

## Make new model calls only when intentionally regenerating

To avoid overwriting the released evidence, start with a new directory. Set `GROQ_API_KEY` in your normal environment. The generator freezes the input hashes, calibrated schemas, settings and schedule, and keeps a shared project cap. It resumes only when the schedule and frozen inputs match.

```bash
python evaluation/prospective/execute_docker.py --calibrate --out results/new-prospective
python evaluation/prospective/generate.py --out results/new-prospective --freeze
python evaluation/prospective/generate.py --out results/new-prospective
python evaluation/prospective/execute_docker.py --generations results/new-prospective/generations --out results/new-prospective/executions --workers 4
python evaluation/prospective/analyze.py --out results/new-prospective
```

Rerunning inference is a new experiment even at temperature zero.

## Independent reviewer packet

`review-packet.csv` has one random repeat per intent, wording, strategy and model with anonymous IDs. Exact trace metadata comments are removed; code may still reveal the condition indirectly. Keep `review-key.json` separate from reviewers. Record oracle correctness, unsupported assertions, whether the requirement is ambiguous, and textual notes. Independently review each precise and less explicit requirement against both listed mutants, including whether the changed behavior is actually required. Use the supplied [cases](cases.json), source revisions and calibration results, without viewing generation-condition labels. The packet is unscored pending independent reviewers.

## Post-hoc fixture probe

The [follow-up protocol](followup-protocol.md) was frozen after the main study. Recompute the complete summary and all observable HTTP 500 log pattern matches without inference:

~~~bash
python evaluation/prospective/analyze_followup.py --parent results/prospective-diagnostic
python evaluation/prospective/verify_artifacts.py --out results/prospective-diagnostic --check
~~~

The [follow-up generation script](followup.py) uses the original experiment's project ledger so both studies share one cap. It creates a separate frozen schedule and never overwrites the main study. The 48 returned test artifacts are replayed by the same restricted container runner.

## Pilot planning for a future experiment

After the main study, run python evaluation/prospective/plan_sample.py --out results/prospective-diagnostic to reproduce the illustrative normal-approximation sample size calculations. They use the prespecified ten-point practical effect and observed within-service paired differences as a pilot. They are limited to the two fixed services and do not provide a powered design for new projects.
