# Groq project-ledger path-alias audit

**Date:** 2026-10-11. During the GPT-OSS 120B Task Manager repeat, the runner supplied the active model ledger as an absolute path while `GROQ_MODEL_LEDGER` retained its relative path. `_sum_model_ledger_spend` used a set of unnormalized `Path` objects, so both references were summed. This conservatively overstated the project-wide total; request reservation was not undercounted and the $20 cap was never approached.

The defect is corrected by resolving all candidate ledger paths before deduplication. A regression test constructs exactly this mixed relative/absolute alias and confirms the model amount is counted once. The project total has been reconciled from the authoritative model ledgers and recorded external Groq cost, retaining the previously established safety buffer:

- Model ledgers: $6.644661075
- External comparator usage: $0.02219355
- Unallocated safety buffer: $0.0002562
- **Corrected total: $6.667110825 / $20**

The 120B repeat itself cost $0.3000942, as recorded in its model ledger. The generated `generation-cost.json` project-total field and shared project ledger were corrected to match this reconciliation. The relevant test and code are `tests/test_project_budget.py` and `reqtest/llm.py`.
