# Groq budget ledger reconciliation

Audit date: 2026-10-11. No provider inference was made during this audit.

The three model ledgers contain **$6.146164275** in client-tracked usage. The 120B ledger separately records **$0.02219355** of actual comparator inference from RESTestBench single-step manifests. Those components total **$6.168357825**. Before the recent test run, the project-wide total was **$6.146420475**; its **$0.000256200** difference above the model-ledger sum is retained as an unallocated safety buffer. Adding the explicitly documented comparator inference gives a conservative authoritative total of **$6.168614025**.

A mocked-inference test had redirected its model ledger to a temporary directory but used the real project ledger. Four test executions therefore added a fake **$0.0000042** apiece. The test now uses a temporary project ledger too, and those **$0.0000168** of test-only increments have been removed from the project total. The regression was verified by rerunning the suite and checking that the workspace ledger stayed unchanged.

The project ledger remains the spending authority. Its balance is **$13.831385975**. ReqTest now reconciles the project ledger against the sum of the model-ledger totals and explicitly recorded external Groq costs associated with that project, using whichever amount is higher. This protects against an undercount if a model-ledger update succeeds but a project-ledger update fails. No API call was made during reconciliation.

## Current ledger reconciliation (2026-10-11 continuation)

The authoritative machine-readable balance is `results/groq-budget-total.json`: **$7.400570025 / $20.00**, leaving **$12.599429975**. This supersedes the earlier balances quoted above; those values are historical snapshots from their respective audits and were not retroactively altered. The current total includes $0.02219355 of externally generated RESTestBench comparator inference and a $0.0002562 unallocated safety buffer. ReqTest's inference client applies a project limit no greater than $20 and reserves estimated prompt plus maximum completion-token cost before transport. The remaining project goal does not authorize exceeding this ceiling.
