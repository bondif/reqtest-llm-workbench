# Matched 120B RAITG replication across four services

**Frozen before 120B inference on 2026-10-11.** This post-hoc replication tests whether the four-service comparison changes when ReqTest and RAITG use Groq `openai/gpt-oss-120b` instead of the previously evaluated 20B model. The public corpus and results are already known, so this is a model-capacity sensitivity analysis, not an independent holdout or confirmatory study.

## Sample, conditions, and outcomes

Include all 172 RAITG v5 requirements and all 293 frozen mutants: httpbin (49/161), FastAPI-restful (40/46), Flaskr (43/32), and FastAPI Task Manager (40/54). Compare ReqTest's inference-only `traceable` strategy with RAITG v5's official requirement-only and source-grounded prompts, parser, deterministic verifier, and at most one official repair. Also score RAITG's published Claude requirement-only and source-grounded artifacts in the same harness. Do not run ReqTest contract here because it is not defined for every service in this four-service set.

Use temperature zero and an 8,000-token completion limit for every new Groq request. Do not edit generated tests by hand. Save per-case output hashes, test source, verifier/repair status, usage/cost records, and the frozen dataset/mutant/source manifest. A test must pass alone on its pristine app before mutant execution; invalid-on-original tests score zero. The primary metric is mean per-requirement fraction of all listed app mutants killed, giving each app equal weight. Bootstrap requirements within each app (10,000 replicates, seed 20261011); report 95% percentile intervals, win/tie/loss, validity, all per-app outcomes, and costs. Published Claude comparisons remain cross-model context; the primary matched comparisons are 120B vs 120B.

This comparison is post hoc within the RAITG corpus. It has one generation per requirement, no seed-to-seed replication, and four applications from one benchmark. It cannot establish field-wide superiority or global originality. Report the 20B and 120B model sensitivity together, even if effects differ.

## Spend control and reproduction

Groq is the only permitted provider. Freeze the current GPT-OSS 120B ledger amount at generation start and cap this experiment at **$5.00 additional** on that model ledger. The shared project cap remains **$20.00** and is enforced on every request. Stop if either cap would be exceeded. Expected inference runs use `RAITG_MODEL=openai/gpt-oss-120b`, `RAITG_EXPERIMENT_NAME=raitg-four-service-120b`, `RAITG_SERVICE_SET=all`, `RAITG_PROTOCOL_PATH=evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md`, and `RAITG_MODEL_EXTENSION_CAP_USD=5.0` with `evaluation/run_raitg_remaining_apps.py`.

```powershell
$env:RAITG_MODEL = "openai/gpt-oss-120b"
$env:RAITG_EXPERIMENT_NAME = "raitg-four-service-120b"
$env:RAITG_SERVICE_SET = "all"
$env:RAITG_PROTOCOL_PATH = "evaluation/RAITG_120B_FOUR_SERVICE_PROTOCOL.md"
$env:RAITG_MODEL_EXTENSION_CAP_USD = "5.0"
python evaluation/run_raitg_remaining_apps.py generate
python evaluation/run_raitg_remaining_apps.py score
python evaluation/analyze_raitg_120b_four_services.py
```
