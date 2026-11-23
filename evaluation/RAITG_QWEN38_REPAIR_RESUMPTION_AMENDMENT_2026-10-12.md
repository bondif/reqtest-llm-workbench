# Repair experiment resumption amendment

Recorded before resuming on 2026-10-12. The first repair attempt stopped at HTTPBin R-HTTPBIN-029 after Groq returned HTTP 503 over capacity. Its outcome is uncertain, and its $0.012657 reservation remains in the shared project ledger. The case is a failed repair in the study denominator and will not be retried.

Resume only cases without a terminal `complete`, `unchanged`, or `error` audit. Keep the original 92 requirements, model, temperature, prompt, output limit, mutation corpus, repair safeguards, and $2 study and $20 project caps. Preserve the failed case's original test. Stop after any new uncertain provider outcome. Treat every provider error or missing repair as a zero improvement over the original test, and report them explicitly.

The Groq status page reported the API fully operational at the time of this amendment, but a transient preview-model capacity error had just occurred. Status did not justify retrying the ambiguous case.

## Second transient capacity stop

A resumed run stopped at Flaskr R-FLASKR-019 on another Groq HTTP 503 over-capacity response. Its $0.012814 reservation also remains charged. The case will not be retried and remains in the denominator. The next resumption again considers only unaudited cases, after a longer backoff, under the same model, protocol, and caps. No finished or uncertain call is repeated.
