# APITestGenie-prompt-derived three-run summary

Three independent single-call generations were evaluated on the same 40 requirements and 91 mutants. Each run is scored separately; no mutant-score-based candidate selection is performed.

| Run | Valid suites | Requirement-equal-weighted kills | Mutants killed | ReqTest minus prompt (95% paired CI) | Groq cost |
|---|---:|---:|---:|---:|---:|
| v4 | 33/40 (82.5%) | 80.0% | 73/91 | +10.0% [+0.0%, +22.5%] | $0.03539340 |
| v5 | 37/40 (92.5%) | 90.0% | 81/91 | +0.0% [-7.5%, +7.5%] | $0.03428730 |
| v6 | 35/40 (87.5%) | 85.0% | 77/91 | +5.0% [-5.0%, +15.0%] | $0.03470400 |

Across runs, 105/120 generated suites passed on the original implementation (87.5%); at least one of the three passed for 38/40 requirements. The mean primary score was 85.0% for the prompt arm and 90.0% for ReqTest traceable (descriptive paired difference +5.0%). Pooled mutants: 231/273 (84.6%).

An exploratory two-stage paired bootstrap gives ReqTest minus prompt 95% CI [-4.2%, +15.0%]. This is not confirmatory: it samples only three generation attempts on one service. The preregistered single-run criterion was not met on any run.

Groq cost for the three arms: $0.10438470. Shared project ledger: $11.17382182/$20.

The results do not reproduce APITestGenie's RAG, model, evaluation oracle, or industrial APIs and do not establish general superiority or methodological originality. See `evaluation/APITESTGENIE_REPLICATE_AMENDMENT.md` for the frozen design and `apitestgenie-prompt-fastapi-40-three-run-summary.json` for run hashes and all per-run values.
