# Matched ReqTest–RAITG executable evaluation protocol

**Status: protocol frozen before ReqTest inference.** This is a full-corpus, post-hoc replication/extension on the public RAITG v5 FastAPI Task Manager requirements, not a new hidden holdout. RAITG previously generated outputs on this corpus; ReqTest has not. The primary purpose is a direct same-model software comparison against the closest located prior system.

## Research question and hypotheses

On the 40 public FastAPI Task Manager requirements and RAITG's 54 frozen executable mutants, does the ReqTest traceable generation workflow produce a higher proportion of valid-on-original, discriminative executable tests than (a) RAITG's requirement-only, verified pipeline, (b) RAITG's source-grounded, verified pipeline, and (c) the community test suite? Does adding OpenAPI contract context in ReqTest improve on its traceable/no-spec arm?

The evaluation is two-sided and exploratory. A ReqTest advantage requires a positive paired requirement-cluster bootstrap interval on the preregistered all-mutants kill rate and no lower valid-on-original rate. We will also report generated-test counts, invalid/collection failures, verification/lint behavior, generation cost, and comparison to the published/verified community baseline. No post-hoc prompt tuning or case exclusion is allowed after inference begins.

## Cases, systems, and fairness

- Cases: all 40 requirements whose `target_app` is `fastapi-task-manager` in RAITG v5 `datasets/fastapi_task_manager.json`.
- Mutants: all 54 entries in the RAITG v5 `mutants_frozen/sut4_mutants.json`; manifest records SHA-256 before run.
- Methods: RAITG `reqonly` (official prompt + verifier/one repair, no source), RAITG `full` (official source-grounded prompt + verifier/one repair), ReqTest `traceable` without OpenAPI, and ReqTest `contract` with the same app's OpenAPI schema. All new generations use Groq `openai/gpt-oss-20b`, temperature zero, one initial generation per requirement, and at most the workflow's single prescribed repair call. All calls go through ReqTest's shared budget client. Existing public RAITG Sonnet runs and community tests are secondary external references only.
- Same execution scorer and clean SUT copy for every arm. ReqTest HTTP requests are routed into the same FastAPI `TestClient` used by RAITG tests; a shared database-reset fixture runs before each test and before importing each requirement module. This avoids host, Docker, and transport differences. The pinned harness uses `httpx==0.27.2` to support the public RAITG tests' `httpx.Client(app=...)` interface. Per-test file hashes and all execution records are retained.
- The first 40 requirements are not a held-out set for RAITG. Interpret this as a matched reproduction on a published development/evaluation corpus; do not use it as independent evidence of field-wide superiority.

## Metrics and analysis

Primary: requirement-clustered mutant-kill rate over all 54 listed mutants; tests failing on the original implementation, empty outputs, and tests statically exceeding the scorer's 60-second per-test runtime limit contribute zero kills. Secondary: valid-on-original requirement rate; conditional mutant score among cases with a valid test; generation/repair cost and test count. We will bootstrap requirements (10,000 resamples, seed 20261010) and report win/tie/loss counts. Generated source is not manually repaired.

## Cost ceiling and stop rule

Inference provider is Groq only. The ReqTest model ledger cap for this extension is $2.00 cumulative for `openai/gpt-oss-20b`, while the shared hard project limit remains $20.00. Requests must reserve input and maximum output before sending through `reqtest.llm.ChatCompletions`; the key is read only from `GROQ_API_KEY`. Stop generation before any request that would cross either cap. Record final aggregate and model-ledger values.

## Provenance

The runner records the RAITG repository commit, package versions, source/dataset/mutant hashes, prompt strategy versions, model, temperature, sample IDs, generation outputs and SHA-256, execution outcomes, and bootstrap seed. Public RAITG v5 release: [repository](https://github.com/javvadivijayprasad/TestCaseGen_Research), [Zenodo DOI 10.5281/zenodo.20285103](https://doi.org/10.5281/zenodo.20285103). The older Research Square version and v5 executable results are distinct artifacts; only v5 code/data/mutants are used here.

## Reproduction command and artifacts

Run `python evaluation/run_raitg_reqtest_comparison.py generate` to generate and preserve the four new arms, then `python evaluation/run_raitg_reqtest_comparison.py score` to score eligible generated tests against the original service and every frozen mutant; this command also scores two post-hoc published RAITG artifact arms. Run `python evaluation/analyze_raitg_reqtest_comparison.py` for paired requirement-cluster bootstrap estimates. Use Python with FastAPI, SQLAlchemy, Pydantic, pytest, requests, and `httpx==0.27.2`. The common harness routes both generated HTTP tests and RAITG in-process tests through FastAPI `TestClient`, with the same in-memory SQLite reset before each test. Outputs and per-requirement logs are written under `results/raitg-task-manager-comparison/`; `sample-manifest.json` records source and corpus hashes and runtime versions. Scoring parses pytest node IDs and treats original-suite failures, empty outputs, and tests exceeding 60 seconds as invalid with zero kills. No generated source is manually edited.

**Post-hoc supplementary check:** after examining the primary outcomes, we also scored RAITG v5's already-published Claude Sonnet 4.6 `reqonly` and `full` artifacts under the same SUT, test environment, and mutation harness. This costs no new inference and is not part of the preregistered primary comparison; report it separately as exploratory.
