# Evaluation protocol (no manuscript)

## Research question

Under inference-only use of the same language model, do explicit requirement-ID/evidence instructions or lexical RAG change the structure and reference-alignment of generated requirement-based test specifications compared with a basic prompting baseline?

## Dataset and partitions

Use the public `centertest/req2test` dataset (85,560 records; English; Java/JUnit, PHP/PHPUnit, TypeScript/Jest, and C#/NUnit fields). Preserve the downloaded source file and record its version, date, checksum, and license/terms in the run log. Use `reqtest split` or `reqtest benchmark`; this assigns exact normalized requirement text to an 80/20 partition with a seeded SHA-256 hash, so exact duplicates stay together. Seed the held-out reservoir sample and report total/sampled sizes. Retrieval examples must come exclusively from the training partition; the default search corpus is a random reservoir sample of at most 2,000 training examples with references for the selected language. The dataset has no published held-out partition; this split is a locally defined evaluation partition, not an official benchmark split. The tool currently sets temperature and leaves provider-default output limits; record endpoint-side settings. The `cot` vs. `traceable` comparison tests an instruction condition, not access to or measurement of hidden reasoning.

For the primary experiment, use a held-out sample selected before generation, e.g. 200 items per language if compute allows. An exploratory 200-item paired traceable-versus-RAG run was completed for Java and PHP; see `results/req2test-expanded-summary.json`. The 120B run showed lexical F1 gains under RAG in Java and PHP; the 20B replication showed a gain in both languages, but PHP schema validity was 0.955 for traceable and 0.970 for RAG. The complete model-stratified metrics and paired intervals are recorded in the combined summary. These are proxies and do not establish semantic correctness. Inspect likely near-duplicates across the split; exact-text grouping cannot prevent semantic leakage. Keep one shared holdout across all prompt conditions.

## Conditions

1. `basic`: same output schema, with a minimal request to generate language-specific test source and linked test cases.
2. `traceable`: the same schema with explicit instructions to preserve requirement IDs, cite concise source evidence, avoid unsupported behavior, and state assumptions.
3. `rag`: the traceable instruction plus top-three BM25 examples sampled from training only. Examples are format guidance and must not add facts.
4. `cot`: traceable instruction asks the model to reason internally but explicitly forbids outputting private chain-of-thought; only short evidence and artifacts are returned.

Use identical model, endpoint, temperature, output limit, and cases across conditions. The 200-item paired replication was run with Groq `openai/gpt-oss-120b` and `openai/gpt-oss-20b`, temperature 0, strict structured output with schema/JSON-object/plain-format fallback, and an 8,192-token completion ceiling. Model-specific results are reported separately; outputs are not pooled. Run at least three independent repetitions for stochastic models. Pin model/version and date. The `cot` vs. `traceable` comparison tests an instruction condition, not access to or measurement of hidden reasoning.

## Outcomes

Report per-case and aggregate JSON validity, schema completeness, correct-ID structural traceability, lexical evidence/input overlap, nonempty output, generated case count, fraction with an explicit assertion, and lexical token F1 against the provided unit test. Include latency and token usage when the provider returns it. Report paired bootstrap intervals for condition differences on the exact shared item IDs.

Do not call these correctness or semantic coverage measures. The dataset contains generated code artifacts and does not provide a validated oracle for every case. Create one shuffled anonymized annotation file across conditions and retain its key separately. Add independent blinded human ratings for requirement coverage, test correctness, unsupported claims (1 = none, 5 = many), and actionability; have two reviewers assess at least a randomized subset, adjudicate disagreements, and report agreement. If software can be executed against an implementation/oracle in future work, report compilation and execution outcomes separately.

## Baseline and comparison discipline

The basic prompt is the internal prompt baseline; BM25-only retrieval is isolated as a condition only when comparing `traceable` with `rag`. A lexical retriever or pre-existing test implementation is not equivalent to generated tests. Published results from other datasets are contextual only. For a direct research comparison, reimplement or reuse a published approach and run it against the same holdout/model/scoring protocol; otherwise avoid claims of outperforming it.

## Threats to validity

- Synthetic/source generation and possible model contamination in Req2Test may favor models with similar training data.
- Gold tests are not executable oracle labels; token overlap rewards shared vocabulary and can penalize valid alternatives.
- Requirement ID echo is an easy structural measure and does not show semantic traceability.
- RAG can leak task semantics through similar algorithmic examples despite exact-duplicate grouping.
- Human ratings introduce subjectivity; blind condition labels, randomized order, a written rubric, and agreement statistics mitigate but do not remove it.
- Results apply to English backend functional requirements and the tested model versions, not general industrial requirements.

## Complementary execution-based study using RESTestBench

Req2Test supports broad prompt/format comparisons but does not provide an executable correctness oracle. Use the ReqTest RESTestBench plugin for the confirmatory effectiveness evaluation. RESTestBench supplies three services, manually reviewed precise and vague versions, and requirement-specific mutants; its requirements-based mutation score is a better construct for whether generated tests detect specified faults. Keep these datasets and claims distinct.

Prespecify service, requirement IDs, precise/vague condition, model identifier, prompt arms, temperature, request cap, mutation-score aggregation, and exclusion rules before inference. Compare the RESTestBench one-pass baseline and each ReqTest arm on the same requirement/model settings where feasible. Report pass rate on the correct implementation, requirement-based mutation score, invalid-test rate, token/cost use, and per-requirement paired differences. Bootstrap at the requirement level, stratified by service and precision condition; with a small pilot, label intervals exploratory. Keep RAG examples outside the evaluation requirement set. Do not use hidden chain-of-thought as an outcome; `cot` is only an internal-reasoning instruction condition.

The plugin conforms to the benchmark's interface, and the official runner has now been exercised with Docker. On precise FastAPI requirements 1–5, ReqTest, RESTestBench's golden tests, and a matched single-step re-run all passed on the valid implementation and killed all 14 mutants. In a seeded six-requirement NestJS sample, ReqTest scored 3/6 valid passes and 8/16 listed mutants killed; the matched single-step scored 3/6 and 9/16, while golden tests scored 5/6 and 14/16. This is exploratory and does not support superiority. The official evaluator outputs were regenerated after the final execution reruns because the first copied summaries were stale; refreshed results agree with raw execution logs. On one NestJS RealWorld requirement, ReqTest and golden tests both passed the valid implementation and killed 2/2 mutants (n=1). A post-hoc prompt ablation added multiple-success-status handling and 20-second request timeouts; across the same six IDs it repaired requirements 3 and 10 but regressed 13 and 25, leaving aggregate performance unchanged at 3/6 valid tests and 8/16 mutants. See `results/restestbench-nestjs-hardened-prompt/`. This selected single-service prompt ablation is exploratory. The .NET TodoApp service was attempted, but its container remained unhealthy and was excluded. On vague FastAPI requirement 1, ReqTest passed the valid service and killed 2/3 mutants; on the precise version it killed 3/3. This one-item wording contrast is descriptive only. The Req2Test automatic scores remain reference-alignment and schema proxies, not a substitute for execution-based evaluation. See `results/evaluation-summary.md` for artifacts and the initial related-work audit for overlapping RAG, traceability, and requirement-test-generation tools.
