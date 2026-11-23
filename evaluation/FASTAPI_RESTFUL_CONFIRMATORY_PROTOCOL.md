# ReqTest second-service executable confirmation

**Status: frozen before ReqTest inference.** This extends the previously completed Task Manager comparison to a second, independently implemented FastAPI service in the public RAITG v5 corpus. It uses all 40 FastAPI-restful requirements and all 46 frozen mutants. This is still a post-hoc replication corpus previously used by RAITG, not a hidden holdout.

## Question and arms

Does ReqTest's traceable workflow produce executable requirement tests on a second service, and does adding OpenAPI contract context improve executable mutation performance? The original four-arm comparison uses ReqTest `traceable`, ReqTest `contract`, and RAITG v5's published Claude Sonnet 4.6 `reqonly` and `full` artifacts. New ReqTest inference is Groq `openai/gpt-oss-20b`, temperature zero. ReqTest output is not edited by hand. Contract repair/regeneration, if triggered, follows the shipped tool's fixed single-attempt policy. A later, explicitly exploratory same-model comparator is frozen separately in [`FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_1.md`](FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_1.md).

## Corpus and execution

Use every `fastapi-restful` requirement in `datasets/combined.json` and every entry in `mutants_frozen/sut2_mutants.json`. Freeze source and input hashes in the manifest. Use ReqTest's runtime FastAPI OpenAPI schema for the two ReqTest arms. Execute generated HTTP requests through the same `requests` API against an in-process FastAPI `TestClient`; RAITG's existing per-test harness supplies the pristine SQLite database reset. Mutant scoring uses RAITG v5's frozen mutant source and scoring procedure, with a 45-second hard process timeout. A separate per-requirement run on the original service records valid-on-original status.

## Outcomes and limits

Report generation success, valid-on-original requirements, aggregate mutation score, invalid/collection errors, inference cost, and arm-by-arm mutant outcomes. These 40 cases and 46 mutants constitute one more service, not independent evidence for field-wide superiority. The published artifacts are post-hoc external baselines. Avoid claims of general superiority or global originality.

## Budget and reproduction

All new model calls use ReqTest's shared budget client and Groq only. The extension cap is $2.00 on the current GPT-OSS 20B ledger, and the shared project cap is $20.00. `evaluation/run_fastapi_restful_confirmation.py generate` resumes from per-requirement logs; `score` makes no model calls. Results are saved under `results/fastapi-restful-confirmation/`.
