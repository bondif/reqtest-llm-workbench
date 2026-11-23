# RAITG Qwen 3.8 sensitivity protocol

## Purpose and status

This is a post-hoc cross-model sensitivity study for ReqTest. It is not a fresh holdout, an independent replication, or by itself evidence that ReqTest is original or superior to prior systems. The public RAITG v5 corpus and earlier ReqTest outputs have already been examined. No paper is being drafted in this phase.

## Research question

On the remaining RAITG v5 services, does ReqTest's requirement-traceable generation produce tests with different executable validity and mutation adequacy than the official RAITG requirement-only generation prompt when both use Groq Qwen 3.8 27B under the same inference limits?

## Sample and treatments

- Include all 92 published requirements for httpbin (49) and Flaskr (43), and all 193 frozen mutants (161 and 32 respectively).
- Generate two arms per requirement: ReqTest `traceable`, and the official RAITG `reqonly` prompt. Use the same Qwen 3.8 27B model, temperature 0, at most 2,048 completion tokens per request, and at most one verification/static-repair call per item.
- The requirement-only arm uses RAITG's published prompt implementation. ReqTest receives the requirement and its normal traceability instruction. No source code is injected into either arm. No training, fine-tuning, retrieval-augmented generation, or chain-of-thought prompting is used. The provider's documented non-reasoning default is used.
- Score the published RAITG requirement-only and full-context artifacts without additional inference as contextual reference arms. They are not same-model treatment controls.

## Outcomes and analysis

The requirement is the unit of pairing. A test suite that fails the unmutated service is invalid and receives zero mutation adequacy. For a valid suite, requirement-level mutation adequacy is the fraction of that service's frozen mutants killed by the suite tests attributed to that requirement. Report validity rate and mutation adequacy separately, plus their product as a conservative effective score. Aggregate services with equal service weights; within each service, average requirements equally. Report paired ReqTest-minus-RAITG effects, bootstrap confidence intervals by resampling requirements within service (10,000 replicates; seed 20261013), and the full per-requirement data. Published artifacts are reported separately.

Report all generated/error/empty/truncated cases, verification findings, repair usage, token counts, and actual Groq cost. Do not exclude failures from denominators. No claims of superiority or novelty will be made from a nonsignificant or mixed result.

## Budget and stopping

The project-wide Groq hard cap is $20. Before inference, maximum estimated reservation must fit the then-current project headroom, and the runner's model extension cap must also remain within it. The Qwen extension cap for this run is $7.90; each request is independently reserved against both the model cap and the project-wide cap before transport. Stop on the first uncertain provider outcome or exhausted cap, and preserve all completed outputs and ledger reservations.

## Reproducibility

Save the source corpus and mutant hashes, exact model and prompts, generation parameters, generated source and per-call audit, cost ledgers, scoring environment, and analysis outputs alongside the result. This protocol was frozen before the Qwen sensitivity inference run.
