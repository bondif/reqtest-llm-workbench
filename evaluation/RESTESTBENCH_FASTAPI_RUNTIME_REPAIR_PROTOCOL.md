# RESTestBench FastAPI execution-feedback repair study

Date: 2026-10-11. Status: frozen before runtime-repair inference. This is an exploratory intervention on an already observed 40-case dataset, not a confirmatory holdout.

## Research question

Can one inference-only repair conditioned on a failed test execution against the unmodified reference service improve ReqTest's contract strategy, while preserving requirement-supported assertions, compared with the same frozen tests without runtime feedback?

The mechanism receives only the natural-language requirement, OpenAPI specification, test source, and failure output from the unmodified service. It never receives mutant identities, mutant source, or mutant execution outcomes. It receives exactly one repair call per originally invalid contract test and one executable validation attempt. The repaired source is then frozen before any mutant is applied. No repair call is made for tests that already pass on the reference service.

## Design and outcomes

- Dataset: the same 40 vague FastAPI requirements and 91 mutants from `results/restestbench-fastapi-precision-sample-40.json`.
- Treatment: `reqtest_contract20` generated test plus at most one execution-feedback repair for each original-service failure; 13 requirement IDs were fixed before treatment.
- Control: same generated source and original evaluator outcomes, with no runtime repair.
- External context: same-model `reqtest_traceable20` and RESTestBench golden outcomes from the completed paired study; these are secondary reference points.
- Model: Groq `openai/gpt-oss-20b`, temperature 0, inference only. Chain-of-thought and RAG are disabled.
- Primary outcome: paired per-requirement change in fraction of all listed mutants killed, equal requirement weights; an invalid-on-reference test gets zero kills. Report mean difference and paired 10,000-resample percentile bootstrap CI, seed 20261011.
- Secondary outcomes: valid-reference pass rate, mutant kills/listed, repaired-source hashes, repair success, and incremental cost. Report all failures and preserve the original 40-case denominator.
- The success criterion for this exploratory run is a positive repair-versus-control paired interval that excludes zero, with no lower valid-reference pass rate. This single post-hoc sample cannot prove superiority over the field or generalize to other services.

## Spend and safeguards

The frozen manifest records a shared-project ledger of $6.12267675 before this run. The additional Groq inference allowance is capped at $0.50 by the GPT-OSS 20B model ledger; the project-wide cumulative limit remains the user's $20. The tool reserves each request before sending. If output is invalid Python/pytest source, the case remains failed; there is no second attempt. Runtime repair is opt-in through `REQTEST_RUNTIME_REPAIR=1`.

## Spend reconciliation and resume amendment

The first runner invocation resolved relative budget paths inside the cached RESTestBench checkout and wrote to checkout-local ledgers. Four repair requests cost $0.01363890 there. This amount was reconciled into the authoritative project and 20B ledgers before any resume; no further inference is allowed without absolute paths to both authoritative ledgers. The frozen manifest records $6.12268095 project spend before treatment. Project spend after reconciliation is $6.13631985; 20B spend is $2.83359720, leaving $0.48636110 under the frozen 20B model cap. The manifest preserves both pre-run and pre-resume spend. A resume guard was added after the first attempts so any test with an existing repair audit cannot trigger a second call; this is a control-flow-only deviation and is hash-recorded in the amended manifest. Full suite remains green (52 tests) after this guard.

## Amendment before remaining repair inference

The first repaired requirement-15 test was rejected on review: it introduced `pytest.skip` and appeared to pass only because a required MailCatcher dependency is absent from the benchmark's running service stack. The whole runner environment also sets a local HTTP proxy. The executor now adds `localhost`, `127.0.0.1`, and `::1` to both proxy-bypass variables for test subprocesses. A proxy-fixed no-repair baseline was rerun on the 13 original failures; all 13 still failed, for substantive mismatches/empty tests or the absent MailCatcher service. The control execution and evaluator files are under `results/restestbench-fastapi-runtime-repair-40/no_repair_proxy_fixed/`.

Before additional model requests, the treatment is restricted to the other eight original failure IDs not yet attempted: 13, 16, 31, 32, 33, 38, 48, and 60. Requirement 15 remains in the original 40-case denominator with zero kills and no repair. Requirements 8, 9, 10, and 11 retain their already-attempted statuses; they will not receive another call and stay at their no-repair baseline outputs. The earlier req-10 candidate is not accepted for treatment: source comparison found that it removed one Python assertion (an apparently redundant status-code assertion), so it violates the newly added no-assertion-removal rule. Three other prior outputs were malformed. The earlier req-15 candidate was rejected for adding skip behavior. All first-attempt sources and audits remain in the initial-run folder for audit. The prompt still receives no mutant data.

Repair acceptance now also requires valid pytest source, no skip/xfail/importorskip calls or markers, and at least as many Python assert statements as the original. Rejected candidate source is retained in the audit and never executed. The exact rule is covered by unit tests. Proxy bypass is applied equally to control and treatment. These safeguards and the control rerun are deviations from the initial frozen runner implementation; their source hashes are recorded in the revised manifest. The shared ledger at amendment freeze is $6.13770315 project / $2.83497210 for GPT-OSS 20B, with $0.48498620 remaining under the same absolute 20B cap of $3.31995830. No more than these eight calls may be made in the treatment.

## Frozen inputs and reproducibility

`results/restestbench-fastapi-runtime-repair-13-manifest.json` records all 13 treatment IDs, the original evaluation/source hashes, benchmark and ReqTest source hashes, and budget ledgers. Raw repair audits are saved beside each test as `*.runtime-repair.json`, including prompt/source hashes, the initial failure, final validation, and cost. No generated test is manually edited.

## Interpretation limits

The sample and original outcomes were inspected before this intervention was designed. The hypothesis is post-hoc. Execution feedback may lead to overfitting observed implementation details even though mutant information is withheld. The prompt explicitly restricts changes to requirement- and contract-supported behavior and forbids weakening assertions, but this safeguard requires source audit. A positive result would support this repair step on this sample only, not algorithmic originality or field-wide superiority.

## Final treatment report (after inference)

The eight eligible cases received one call each. Four candidates passed on the valid service (IDs 13, 16, 32, 33); candidates for 31, 38, and 48 were rejected by the source safeguards, and candidate 60 failed valid-service validation. On these eight paired requirements, valid-service passes increased from 0/8 to 4/8. The mean equal-requirement mutant kill rate changed from 0/8 to 22.9% (5/19 mutants); the percentile bootstrap interval was 6.3–43.8 percentage points, while the exact two-sided paired sign-flip test was p=0.25. On these same IDs, existing RESTestBench golden tests passed 8/8 and killed 19/19 listed mutants, exceeding the repaired arm. This does not demonstrate superiority or originality. The treatment cost from repair sidecars was $0.00544598. The authoritative cumulative project ledger ended at $6.143157525 of the $20 limit. Detailed outcomes are in `results/restestbench-fastapi-runtime-repair-40/runtime-repair-eight-case-analysis.md` and its JSON companion. The pilot remains post-hoc and exploratory.
