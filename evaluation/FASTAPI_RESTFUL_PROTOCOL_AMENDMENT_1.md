# Amendment 1: same-model RAITG comparator on FastAPI-restful

**Frozen before new model inference on 2026-10-10.** The initial FastAPI-restful comparison used RAITG's published Claude Sonnet artifacts and therefore did not control for model choice. After those results were known, this amendment adds two explicitly exploratory arms using the official RAITG v5 prompts and verifier with the same Groq `openai/gpt-oss-20b` used by ReqTest. It does not replace or relabel the preregistered/post-hoc results in the original report.

## Added arms

- `raitg_gptoss_reqonly`: official RAITG v5 requirement-only prompt (`inject_source=False`), JSON extraction, deterministic verifier, and at most one official repair prompt.
- `raitg_gptoss_full`: official RAITG v5 source-grounded prompt, with the same JSON extraction, verifier, and one-repair policy.

All 40 FastAPI-restful requirements and 46 SUT2 mutants are retained. Model, provider, temperature, HTTP bridge, pristine-database reset, validity rule, mutant scorer, and test timeout match the prior FastAPI-restful evaluation. Generated artifacts are saved before scoring and receive no manual code edits. Same-model runs are scored alongside ReqTest traceable/contract and RAITG published artifacts in a single invocation of the current scorer. The primary follow-up comparison is ReqTest contract versus same-model RAITG full; secondary comparisons are traceable versus RAITG reqonly and contract versus traceable.

## Analysis and budget

The primary outcome is the mean requirement-clustered proportion of 46 mutants killed by a generated test that first passes on the original service; tests invalid on the original count zero. Report validity separately, per-mutant kills, paired bootstrap intervals (10,000 resamples; seed 20261010), win/tie/loss counts, verifier repair calls, and actual provider token cost. This is an exploratory, post-hoc extension because earlier ReqTest and published-baseline results are already known. It can reduce model confounding but cannot independently validate a field-wide claim.

Inference uses Groq `openai/gpt-oss-20b` only, temperature zero. Reserve at most an additional $1.00 on that model ledger for this follow-up; the shared project ceiling remains $20.00. Stop before any request that would exceed either bound. The implementation is `evaluation/run_fastapi_restful_same_model_raitg.py`; generation resumes from durable per-requirement logs. Then run `python evaluation/run_fastapi_restful_confirmation.py score` to score all six arms and `python evaluation/analyze_fastapi_restful_confirmation.py` for the paired analysis. Do not change prompts after the first call.
