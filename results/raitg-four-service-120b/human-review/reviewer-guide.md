# Independent review instructions

Please rate the test source shown for each requirement. The rows are randomized and labeled with anonymous IDs. The study compares two methods, but their names and the row-to-method mapping are withheld until ratings are returned. Source-code style may still provide clues.

Rate each dimension from 1 (low) to 5 (high), except **Unsupported claims**, where 1 means no important unsupported behavior and 5 means several important unsupported behaviors. Leave a score blank if you cannot assess it and explain why in `comments`.

- **Requirement coverage:** 1 = misses the central behavior; 5 = checks all important behaviors stated.
- **Test correctness:** 1 = materially incorrect or likely to fail for the specified behavior; 5 = semantically correct and well formed for the requirement.
- **Unsupported claims:** 1 = no material behavior is assumed beyond the requirement; 5 = several important behaviors or expected results are unsupported. Lower is better.
- **Actionability:** 1 = not usable without substantial redesign; 5 = usable with only routine environment configuration.

Use the requirement context and code in each row. Do not execute the test or infer a score from its style. Complete the ratings independently; please do not discuss individual items with the other reviewer before both files are submitted. Put your reviewer identifier in `reviewer_id` on each rated row.
