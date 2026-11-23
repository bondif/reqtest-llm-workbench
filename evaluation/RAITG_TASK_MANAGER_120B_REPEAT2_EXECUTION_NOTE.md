# Execution note for 120B repeat 2 (after protocol freeze)

Protocol: `evaluation/RAITG_TASK_MANAGER_120B_REPEAT2_PROTOCOL.md`.

The initial `generate` invocation found the pinned FastAPI/SQLAlchemy study packages were absent from the active interpreter's import path. Both ReqTest arms wrote `ModuleNotFoundError: No module named 'fastapi'` before any provider call; the run cost at that point was $0.23194725 for the two completed RAITG arms. This was treated as a setup fault, not a test-generation failure. The runner's resume behavior skipped completed RAITG cases and regenerated incomplete ReqTest cases after setting `PYTHONPATH` to the vendored `evaluation/raitg-study-python` environment. A preflight import printed FastAPI 0.143.0 before resuming.

All four arms then completed 40/40 requirements. Scoring completed all six arms over the frozen 54 mutants. `scores-all.json` records `scorer_setup_failure: false` throughout; the only mutant timeout was one RAITG requirement-only case. The final incremental cost was $0.30008025, below the frozen $0.75 extension cap. Shared project ledger after reconciliation: $6.967191075/$20.

This execution note documents a procedural environment correction after protocol freeze. No prompt, sample, model, temperature, scoring rule, or exclusion changed.
