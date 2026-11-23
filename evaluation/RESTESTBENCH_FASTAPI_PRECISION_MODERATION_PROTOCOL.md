# RESTestBench FastAPI requirement-precision moderation protocol

Date: 2026-10-11. Status: post-hoc exploratory analysis of the benchmark's public precise/vague requirement pairs. The requirement sample is the full fixed 40-case census from the existing manifest `results/restestbench-fastapi-unscored-sample-40.json`; no cases will be selected or excluded after results are observed.

## Question and hypotheses

Does requirement wording precision change the relative mutation-testing performance of ReqTest's OpenAPI contract workflow versus its traceable workflow? The prespecified primary estimand is the interaction (difference-in-differences):

`(contract − traceable mutation score on vague text) − (contract − traceable mutation score on precise text)`.

A positive effect means the contract workflow's relative score is less harmed (or more helped) by vague wording. The primary outcome is each requirement's fraction of all listed mutants killed; invalid tests contribute zero. The interaction is estimated with equal requirement weights and a paired requirement-cluster bootstrap (10,000 resamples; seed 20261011). Positive-direction evidence requires the 95% percentile interval to be wholly above zero. We will also report the contract-minus-traceable effects and validity rates separately under each wording condition.

This test cannot establish general ReqTest superiority: it uses one FastAPI service, one fixed set of 40 cases, one generation per cell, and a post-hoc extension after precise-condition outcomes were already inspected. It is exploratory even though all four generation cells will be run from a frozen source snapshot.

## Conditions

Full paired 2×2 design: 40 precise requirement inputs and their 40 benchmark-provided vague counterparts, each generated using both `reqtest_contract20` and `reqtest_traceable20`. Same Groq model `openai/gpt-oss-20b`, temperature 0, official RESTestBench generator/executor/evaluator, 60-second generated-test timeout, and same local Windows loopback patch. Contract uses requirement-relevant OpenAPI retrieval, runtime OpenAPI when reachable, static lint, and at most one repair. Traceable uses the full OpenAPI specification with explicit requirement-to-assertion instructions. RAG is off; no chain-of-thought instruction or reasoning output is requested. Golden tests are unchanged and come from the benchmark; their existing results are a descriptive reference, not a generated factorial condition.

## Frozen sample and implementation

The exact requirements, precise and vague text hashes, mutant counts, golden-test hashes, benchmark commit, local runner/source hashes, and parent sample-manifest hash are in `results/restestbench-fastapi-precision-sample-40.json` (SHA-256 `6e51d0c2f7b4f913730921729e45a9b3a7e92a84116afbc90729fefb1c6e90c0`). The sample contains 40 requirements and 91 listed mutants. The benchmark commit is `4decc1e36ea3dd41b64ce3e3ac6a85bc72df36ae`; local Windows and runner modifications are hashed in the manifest. All four new output arms will be saved separately under `results/restestbench-fastapi-precision-moderation-40/` and the raw Groq responses/costs will remain in the shared project ledger.

The Groq incremental run cap is $1.00; the shared cumulative project cap remains the user's $20.00 limit. The run stops if either cap is reached. The prior precise outputs and hand-authored golden outcomes are preserved; new precise outputs are regenerated so all factorial cells use the source/model configuration recorded above.

## Execution audit (added after the frozen protocol)

The traceable vague execution briefly overlapped with a second runner that reset the shared FastAPI service. The second runner was stopped. Requirement 30 was replayed alone against the saved generated test and its five mutant outcomes were replaced from that clean run; all other requirement-level classifications remain from the original completed evaluator output. The replay disagreed with the earlier outcomes for requirement 30, so this correction is retained in the raw `evaluation_results.json` and disclosed in `analysis.json`. The saved `execution_results.json` for this arm contains the clean requirement-30 replay only. Aggregate attempted counts in the analysis therefore use evaluator kill/survival classifications, not that partial execution file.

## Reporting

Report all four cell-level valid-test and mutant outcomes, individual and aggregate generation costs, failed inference cases in their original denominators, the primary interaction with its bootstrap interval, and both condition-specific effects. Report no aggregate multi-service effect and make no field-wide or algorithmic-novelty claim from this single-service study. The analysis is exploratory because prior precise results are known.
