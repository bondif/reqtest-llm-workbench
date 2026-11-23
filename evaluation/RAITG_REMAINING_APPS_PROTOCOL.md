# Post-hoc RAITG remaining-services extension

**Frozen before any new inference on 2026-10-10.** This extension scores ReqTest and RAITG on the two services not included in the earlier paired execution analysis: httpbin (49 requirements, 161 frozen mutants) and Flaskr (43 requirements, 32 frozen mutants). The existing Task Manager and FastAPI-restful findings are already known, so this is not an independent confirmatory study. The source corpus and mutants are public RAITG v5.0.0 artifacts; this extension measures transfer within that benchmark, not to independent systems.

## Conditions

All new inference uses Groq `openai/gpt-oss-20b`, temperature zero. The ReqTest arm uses the existing `traceable` strategy without API-contract input because one service is a Flask application without an OpenAPI contract. RAITG arms use its official v5 requirement-only and source-grounded prompts, parser, deterministic verifier, and at most one official repair. Also score the published RAITG requirement-only/source-grounded artifacts without new inference. No output is edited by hand. Preserve raw generation audits and source hashes.

The primary comparison is ReqTest traceable versus same-model RAITG requirement-only, averaged equally across the two services. Secondary comparisons are traceable versus same-model source-grounded and both published RAITG conditions. A test contributes to mutation scoring only if it passes independently on the pristine service. Report valid-on-original rate, requirement-clustered proportion of all listed mutants killed (invalid generated tests score zero), mutant-level outcomes, per-service outcomes, provider cost, and paired intervals. This extension will later be pooled with the two previously scored services using equal service weights and within-service requirement resampling; do not treat requirements or mutants as independent software systems.

For each service, include all its public requirements and all frozen mutants: httpbin IDs `R-HTTPBIN-*`, SUT1 mutants; Flaskr IDs `R-FLASKR-*`, SUT3 mutants. The in-process requests bridge and official RAITG harness are used unchanged. Each test is executed on a fresh pytest process against the pristine service; mutation scoring uses the RAITG source mutations and baseline-failure subtraction with UTF-8 source restoration.

## Spend ceiling and reproduction

Cap this extension at an additional **$2.00** cumulative on the GPT-OSS 20B model ledger. The existing shared Groq project hard cap of $20 remains authoritative. The request guard must reserve maximum prompt and completion cost before every call. Stop generation if either limit would be exceeded. No provider other than Groq may be used.

Implementation: `evaluation/run_raitg_remaining_apps.py`. It has `generate` and `score` modes and resumes only from complete per-requirement artifacts. Reproduce the final two-app aggregate with `evaluation/analyze_raitg_four_services.py`. This is exploratory/post hoc; neither this extension nor the expanded analysis can prove global originality or superiority over all published systems.
