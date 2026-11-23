# Alloy 120B supplementary exploratory protocol

Date frozen: 2026-10-11, before 120B inference. This supplementary run checks whether the very low 20B solver yield is mainly model-size dependent. It does not replace the preregistered 20B outcome and cannot establish method novelty.

- Dataset: same public FM 2026 Alloy benchmark, 43 requirements/four Alloy models.
- Conditions: GPT-OSS 120B on Groq, temperature 0, same order, same few-shot primer, same model/prior requirements, identical six-case output contract and local validation; basic vs traceable evidence instruction.
- No provider JSON response mode, CoT, repair calls, manual edits, fine-tuning, or condition-specific scoring changes.
- Analysis: same local source newline normalization, AlloyTools solver, robust author-analyzer copy with disclosed zero-denominator and completeness guards, and 10k model-stratified paired bootstrap.
- Failure handling: request/format/validation failures contribute zero valid tests; incomplete outputs cannot be complete.
- Spend gates: model ledger cap $4.45 cumulative for GPT-OSS 120B, project-wide ledger gate $20.00, both checked per request; pre-run 120B ledger $3.7019679 and project ledger $7.203504825.

Commands:

```powershell
python -m reqtest.cli alloy-generate data/cache/alloy-llm-testing/prepare/results/dataset.json --model openai/gpt-oss-120b --strategy basic --primer data/cache/alloy-llm-testing/prompt_few.txt --max-cost-usd 4.45 --max-completion-tokens 8192 --out results/alloy-formal-evaluation/basic-120b.jsonl
python -m reqtest.cli alloy-generate data/cache/alloy-llm-testing/prepare/results/dataset.json --model openai/gpt-oss-120b --strategy traceable --primer data/cache/alloy-llm-testing/prompt_few.txt --max-cost-usd 4.45 --max-completion-tokens 8192 --out results/alloy-formal-evaluation/traceable-120b.jsonl
```
