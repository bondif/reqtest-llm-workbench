# Source retrieval extension: exploratory protocol

Recorded 2026-10-12 before new source-retrieval inference. Prior ReqTest and RAITG outcomes on these applications are known, so this is a post-hoc method-development experiment, not a confirmatory holdout.

## Question and arms

Can a small requirement-relevant slice of application source improve ReqTest's executable tests on the public RAITG httpbin and Flaskr cases? Run all 49 httpbin and 43 Flaskr requirements against the frozen 161 and 32 mutants. Compare ReqTest `source_rag` with the existing Qwen `traceable` artifacts, the newly generated same-model RAITG full-source arm, and the published RAITG artifacts. The two new arms use Groq `qwen/qwen3.8-27b`, temperature zero, 2048 maximum completion tokens, no fine-tuning, no mutant information in prompts, and the existing one-repair RAITG verifier policy. ReqTest has no runtime repair in this arm.

`source_rag` uses lexical retrieval of at most four Python functions or methods and 12,000 source characters from the pristine application tree. The requirement statement identifies the query. Test files and mutant definitions are excluded. This is a software implementation experiment, not a claim that source retrieval itself is novel. The RAITG full-source prompt uses its official source loader and fixed source budget.

## Outcome and limitations

Score every case, including generation errors, with the corrected cookie-aware bridge. A generated script counts only when it passes the pristine service. Primary outcome is the mean of each service's requirement-level fraction of frozen mutants killed, giving services equal weight. Report valid-on-pristine counts, paired requirement bootstrap intervals, generated source hashes, inference costs, and all transport errors. Compare Qwen-generated arms causally only within this fixed dataset and model; published RAITG artifacts are contextual because they used a different model. If the point estimate is negative or the interval includes zero, report that superiority is unsupported. Even a positive interval would not establish global originality or general superiority.

## Spend and stopping

The new Qwen arm generation has an additional model-ledger cap of $6.50 from its initial value, while the existing shared project hard cap remains $20 inclusive of unresolved reservations. The durable pre-request reservation guard checks both. Do not retry an uncertain provider outcome. Preserve its error record and reservation; continue only with other requirements after an explicit amendment. No inference outside Groq.

Software and runner: `reqtest/retrieval.py`, `reqtest/restestbench.py`, `evaluation/run_raitg_remaining_apps.py`. Frozen input roots: `results/raitg-four-app-comparison/suts/sut1_httpbin` and `sut3_flaskr`.
