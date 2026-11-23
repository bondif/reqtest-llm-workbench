# Source retrieval experiment: provider transport amendment

The first generation pass stopped after HTTPBin requirement R-HTTPBIN-043 returned Groq HTTP 503. The request outcome is uncertain. Its generated case remains an error, and the $0.012566 budget reservation remains charged against the project cap. No retry of this case is authorized by this amendment.

Resume the same frozen protocol only for requirements without a terminal `complete` or `error` audit. If another uncertain request occurs, stop again and record a further amendment before continuing. Include every error case as zero in the primary outcome. This handling was specified before inspecting any mutant outcome from this experiment.

The next pass stopped on HTTPBin R-HTTPBIN-048, also Groq HTTP 503. Its $0.012836 reservation remains pending, and that case is an error. For any further 503 overcapacity response in this run, preserve the terminal error and reservation, then continue only with as-yet-unattempted requirements after inspecting the per-case audit. This deterministic policy avoids selecting retries by observed test outcome. Other provider errors still stop the run for review.
