# Qwen 3.8 27B blinded automated ratings

This is an exploratory second-model assessment of the same 160 anonymous test artifacts (80 paired requirements across four services). Groq `qwen/qwen3.8-27b` was called with reasoning disabled; condition labels were not included in judge prompts. The model is currently marked preview by Groq. These ratings are not human review or a validity study of automated judges.

## Reproduction

From the repository root, with `GROQ_API_KEY` configured, run `python evaluation/run_raitg_qwen38_judge.py`. The runner enforces a $1 incremental run cap and the shared project spend ceiling. It appends raw usage/cost records to `responses.jsonl` and writes anonymous ratings to `ratings.csv`. Analysis scripts read the saved ratings and make no inference calls:

```powershell
python evaluation/analyze_raitg_auto_judge.py --assessor qwen38
python evaluation/analyze_raitg_evidence_alignment.py --ratings results/raitg-four-service-120b/human-review/auto-judge-qwen38/ratings.csv --out results/raitg-four-service-120b/human-review/auto-judge-qwen38/evidence-alignment.json
python evaluation/analyze_raitg_cross_judge.py
```

The recorded Qwen run cost $0.2007024. ReqTest minus published RAITG correctness was −0.6875/5 (95% CI −0.9625 to −0.4125). Automated judges' weighted kappa was 0.370; this is not human inter-rater reliability. Human annotations remain outstanding.
