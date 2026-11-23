# RESTestBench FastAPI runtime-repair context ablation

**Date:** 2026-10-11. **Status:** frozen before ablation inference. This is an exploratory post-hoc analysis of eight previously selected FastAPI cases. It does not replace the earlier repair-vs-no-repair protocol.

## Question

On the same failed generated tests, does adding the natural-language requirement and relevant OpenAPI context to a one-shot, mutant-blind repair prompt improve valid-service execution or mutant detection over a prompt that sees only the failed test and its execution diagnostic?

This tests the incremental value of ReqTest's requirement/contract context. The failure-only arm is conceptually related to execution-feedback refinement in TestPilot, but it is **not** a reproduction of TestPilot: the language, benchmark, prompts, and code context differ.

## Frozen design

- Cases: RESTestBench FastAPI vague requirements 13, 16, 31, 32, 33, 38, 48, and 60, frozen previously as the eligible repair sample. Each original baseline test failed on the unmodified service.
- Context arm A (already completed): one repair inference call receives requirement, requirement-relevant OpenAPI context, test source, and reference-service failure output.
- Context arm B (this run): one repair inference call receives only test source and reference-service failure output. It receives no natural-language requirement or OpenAPI schema/operation context.
- Both arms: same Groq `openai/gpt-oss-20b`, temperature 0, same initial test source, one repair call, same unmodified reference service, same proxy bypass, same post-generation rules (valid pytest source, no skip/xfail/importorskip, no assertion-count decrease), then official RESTestBench mutation execution. Mutants are not exposed to either repair prompt. No CoT or RAG.
- Control source: the proxy-fixed no-repair artifact directory. The eight selected test files will be copied byte-for-byte before inference; their hashes are recorded in the manifest.
- Primary outcome: paired per-requirement difference in mutant kill rate (killed / all listed mutants), equal requirement weights. Secondary outcomes: valid-service pass count, total mutant kills, safeguards, and inference cost. Report all eight cases.
- Uncertainty: paired 10,000-resample percentile bootstrap CI (seed 20261011) and exact two-sided sign-flip test. This small post-hoc sample is exploratory; intervals and tests do not support broad generalization.
- Interpretation: advantage for the context arm is a small-sample component signal only. It cannot prove originality over prior requirement-driven API testing or establish field-wide superiority. Same-case RESTestBench golden results (8/8 valid, 19/19 mutants) are retained as an external reference.

## Inference ceiling and stop rules

At freeze, cumulative project Groq ledger: **$6.143157525 / $20.00**. GPT-OSS 20B model ledger: **$2.840418075**. Maximum additional model spend for this ablation: **$0.05**; set the absolute `REQTEST_MAX_COST_USD` to **$2.890418075** and use the existing authoritative model ledger together with the shared project ledger. No automatic retry; every requirement has an attempt sidecar, and any existing attempt is not repeated. No extra inference is authorized by this protocol after the eight cases have been attempted or the ablation cap is reached.

## Provenance

The protocol and manifest are frozen before inference. Source tests, code, prompts, repaired candidates, costs, and output hashes are stored under `results/restestbench-fastapi-runtime-repair-40/context-ablation/`. The independent treatment analysis is stored beside those raw artifacts.

## Final outcome

All eight failure-only cases received exactly one call. Six repaired tests passed on the reference service; two did not. No candidate triggered source-safeguard rejection. The official evaluator scored 8/19 listed mutants killed (33.3% mean per-requirement kill rate), compared with 5/19 (22.9%) for requirement/OpenAPI context. Failure-only minus context had a +10.4 pp mean paired kill-rate difference (95% bootstrap CI −12.5 to +33.3 pp; exact sign-flip p=0.50) and +25 pp valid-pass difference (CI −25 to +62.5 pp; exact p=0.625). These results do not support an incremental benefit from requirement/OpenAPI context; the point estimates favor failure-only but are inconclusive. The same-case RESTestBench golden tests achieved 8/8 valid passes and 19/19 mutants killed, exceeding both repair conditions. Failure-only inference cost $0.00279315. Final cumulative project spend was $6.145954875/$20. Detailed results are in `results/restestbench-fastapi-runtime-repair-40/context-ablation-analysis.md` and its JSON companion.
