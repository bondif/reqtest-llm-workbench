# Official RESTestBench replay of validation-gated fallback

This is a host-run replay through RESTestBench's generator, executor, and evaluator with the pinned FastAPI source and requirements. The selector used valid-reference outcomes from previous arms only; this exact 40-requirement set had already been evaluated, so this replay is an implementation validation, not a prospective quality experiment. No LLM inference was used.

The replay passed the fail-closed run checker. The CLI generated 40 selected suites, 95.0% (38/40) passed the unmutated implementation, and 84/91 listed mutants were killed (92.3% pooled). Requirement-equal-weighted mutant kill rate was 92.5%; the saved traceable arm was 90.0%. Paired fallback-minus-traceable difference was +2.5% (requirement bootstrap 95% interval [+0.0%, +7.5%]).

The independent audit verified all 40 replayed test files against their selected source hashes, all 40 reference pass/fail outcomes against the selection record, and all 40 per-requirement mutant kill sets against the selected source-run artifacts. The 26 Python source files in the service working tree were restored to match the original after execution. Five mutants were skipped by the RESTestBench runner. This is a host-run deployment because Docker Desktop's engine was unavailable; the benchmark service source, mutations, test executor, and evaluator were used.

The result reproduces the post-hoc point estimates; the interval still includes zero. It supports that the selector and replay adapter work with the official harness, not that they improve over existing methods or are original.

Machine-readable per-requirement audit: [`validation-gated-fallback-official-replay.json`](validation-gated-fallback-official-replay.json).
