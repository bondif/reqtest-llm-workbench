# Qwen sensitivity resumption amendment (2026-10-12)

This amendment follows the interruption recorded in `results/raitg-qwen38-sensitivity/run-status.json`. It does not replace the frozen protocol or erase any outputs, errors, or reservations.

## Basis for resuming

After two HTTP 503 over-capacity responses and a transport failure, inference was stopped. Before any resumed inference, the public Groq status page was checked and reported the service fully operational; Qwen 3.8 27B was listed among preview models. This is a provider-status check, not a guarantee of per-model capacity.

## Deviations and safeguards

- Keep all three affected requirement cases as generation errors. Do not retry them; their outcomes remain in the denominator and score zero under the frozen protocol.
- Resume only cases with no prior per-case audit log. Existing complete and error logs are terminal and skipped by the runner.
- Preserve all three pending reservations. Do not infer that an HTTP 503 or transport failure incurred zero cost.
- Use the same model, prompts, temperature, 2,048 completion-token cap, arms, dataset, and scoring rules as the frozen protocol.
- Re-run exact preflight immediately before resumption. Each request continues to reserve against both the model extension cap and $20 project-wide hard cap.
- If any resumed inference outcome is uncertain, stop immediately and preserve its reservation. Do not retry that case or continue to the next case.

This is a post-hoc interrupted-run resumption, not an independent replication, fresh holdout, or confirmation of originality. Report the protocol amendment and interruptions with the results.
