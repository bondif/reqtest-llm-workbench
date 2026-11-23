# Exploratory Qwen runtime repair protocol

Frozen before repair inference on 2026-10-12. This is a post-hoc follow-up after inspecting the two-service Qwen sensitivity outcomes. It is not a new holdout or a preregistered superiority test.

## Question and sample

For each of the 92 RAITG v5 HTTPBin and Flaskr requirements, start with the already saved ReqTest Qwen traceable test file. Cases that pass the unmodified service remain unchanged. For each failed case with source, make at most one Qwen 3.8 27B runtime repair request using its requirement, original source, and diagnostic from the unmodified service only. The three HTTPBin generation-error cases remain failures; do not retry them. Do not expose mutant outcomes to the repair model.

## Constraints and outcomes

Use the current ReqTest runtime repair prompt, temperature 0, maximum 2,048 completion tokens, no training, no retrieval, and no chain-of-thought prompt. Retain the original test function names and all original assertion expressions; reject source that skips, xfails, or otherwise violates ReqTest's static repair safeguards. Save every original and candidate source, diagnostic, rejection reason, prompt hash, and provider usage. Never retry an ambiguous provider outcome automatically.

Score the resulting 92-case portfolio with the same frozen SUTs, official RAITG harness, 193 mutants, active-script validity rule, and requirement-level metrics as the corrected Qwen sensitivity. Failed and rejected cases retain their original failing test and score zero. Compare the repaired portfolio with the original ReqTest Qwen run and both published RAITG reference arms. Treat all inferential intervals as exploratory because this repair strategy was selected after outcomes were seen and is evaluated on the same two services.

## Budget

Use Groq only. Reserve a maximum study extension of $2.00 on top of the current Qwen model ledger, while preserving the shared $20 project cap and all existing pending reservations. Stop before any request whose worst-case reservation exceeds either limit.
