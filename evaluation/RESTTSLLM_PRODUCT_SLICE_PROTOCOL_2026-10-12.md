# Exploratory ProductService comparison protocol

## Purpose and status

This is a post-hoc exploratory expansion of the CategoryService evaluation. It was frozen before the new ProductService generations and mutation runs. It adds a second service in the same pinned RestTSLLM Supermarket API; it is not an independent project or confirmatory study.

## Fixed task and generation settings

Five ReqTest `contract` tests will be generated from the same cached OpenAPI specification at temperature 0.2 using Groq `openai/gpt-oss-20b`, with 4,096 maximum completion tokens. The requirement is:

> Create a category using a unique non-empty name no longer than 30 characters. Create a product with a unique non-empty name of at most 50 characters, a quantity in the documented range 0–100, unit `Gram`, and the created category ID. Verify the successful response contains a positive product ID and the requested name, quantity, and unit. Verify the category-filtered products list contains the created product. Update the product by its ID and verify the returned changed name and quantity. Delete it and verify the delete response and that it no longer appears in the category-filtered list. Verify a 51-character product name, quantity 101, and an unknown category ID each produce HTTP 400. Use unique values and do not assume an existing category or product ID.

The runtime OpenAPI endpoint is disabled. No RAG, chain-of-thought strategy, training, or fine-tuning is used. A single static/source repair is allowed and recorded; generated source is never manually edited or repaired after execution. Keep the existing model-specific $4.10 cap and the project-wide $20 ceiling; if the existing guard refuses a request, stop without raising either cap.

## Frozen evaluation

1. Generate exactly five independent samples. Save all completion outputs, metadata, contract audits, costs, and source hashes.
2. Require Python syntax and static-contract checks, then run each candidate once against the unchanged reference through the checked-in bridge. Failed generations or reference tests are reported and not mutation-scored.
3. Mutate only `**/Services/ProductService.cs` with Stryker.NET 5.0.0, `Advanced`, `disable-mix-mutants=true`, and `additional-timeout=5000`. Include no-coverage eligible mutants in the denominator, and verify the same mutant IDs in every run.
4. Run the same mutation configuration against each of the six reference-valid published RestTSLLM full model suites. Require an unchanged-reference pass first. Exclude Llama and Qwen under the same validity rule used in the category slice.
5. Report each run, median, range, generation/reference validity, cost, and paired mutant IDs. Do not use significance tests or generalize beyond these two manually chosen service slices in this one API.

## Limitations

All six baseline suites are published artifacts from a different prompt/task formulation and use C#/xUnit, while ReqTest receives one natural-language statement and generates Python/pytest. The API source and mutant IDs are matched, but prompt wording, output language, and suite sizes are not. A positive outcome remains descriptive evidence for this pinned API only, not causal evidence, field-wide superiority, or proof of originality.
