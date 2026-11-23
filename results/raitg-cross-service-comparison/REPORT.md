# Cross-service matched comparison with RAITG v5

## Design

This post-hoc analysis combines two 40-requirement services from the public RAITG v5 corpus: FastAPI Task Manager (54 frozen mutants) and FastAPI-restful (46 frozen mutants). ReqTest traceable and contract, and RAITG requirement-only/source-grounded prompts, were compared using Groq GPT-OSS 20B at temperature zero on both services. The dataset had previously been used by RAITG; this is not a hidden holdout. Per-service results are retained rather than obscured by pooling.

The analysis averages the two service-specific mean requirement–mutant scores with equal service weight. Its bootstrap resamples requirements within each service (10,000 replicates, seed 20261010), preserving the 40-case size of each app. This estimates variation over requirements within these two apps, not variation over software systems, models, or generations.

## Same-model results

| ReqTest arm vs RAITG arm | Task Manager valid | FastAPI-restful valid | Equal-weight validity difference | Mean requirement–mutant score difference (95% stratified bootstrap CI) |
|---|---:|---:|---:|---:|
| Traceable vs requirement-only | 30/40 vs 2/40 | 5/40 vs 0/40 | **+41.25 pp** (CI +32.5 to +50.0) | **+3.15 pp** (CI +2.08 to +4.28) |
| OpenAPI contract vs source-grounded | 32/40 vs 2/40 | 12/40 vs 0/40 | **+52.5 pp** (CI +42.5 to +62.5) | **+3.99 pp** (CI +2.76 to +5.27) |

In the 80 paired requirements for contract vs source-grounded, ReqTest won on 28 requirements, tied on 52, and lost on none. For traceable vs requirement-only, the corresponding counts were 25, 54, and 1. At FastAPI-restful, both same-model RAITG arms passed 0/40 tests on the original service. Their result is a property of these exact generation runs and configuration; it should not be generalized to RAITG's published model or all RAITG use.

The FastAPI-restful same-model generation first used a 2,500 completion-token limit. Logs showed empty/truncated responses, so an amendment increased the limit to 8,000 for cases with empty outputs or fewer than three parsed tests. Superseded outputs/logs are retained in `results/fastapi-restful-confirmation/superseded-incomplete-2500-tokens/`. Five requirement-only and two full-arm outputs with at least three tests were retained from the first attempt; the other 73 cases were rerun. Seven still had fewer than three tests after the official single repair and all 40 requirements in both RAITG arms failed original-service validation. The enlarged generation plus the first attempt cost **$0.34576095**, within the amendment's original $1 cap.

## Published RAITG comparison and interpretation

Against RAITG's published Claude Sonnet 4.6 source-grounded artifacts, the cross-service contract-minus-RAITG mean requirement–mutant score difference was **−0.154 pp** (95% CI **−4.44 to +3.32 pp**); validity differed by **+7.5 pp** (CI **−3.75 to +18.75 pp**). This does not establish superiority over RAITG's published source-grounded work. The Task Manager case remains an especially clear counterexample: published RAITG source-grounded tests killed 53/54 mutants, while ReqTest contract killed 22/54.

The matched GPT-OSS results provide evidence of a repeatable advantage over the exact same-model RAITG prompt pipeline on these two applications, including more tests that pass the unmodified service and higher requirement-level mutant scores. Because both samples are from one previously used benchmark, the RAITG same-model outputs show severe validity failures, and the published source-grounded arm is not beaten, this does not prove general superiority or global originality. The defensible contribution remains an integrated inference-only software package with a reproducible, budgeted, execution-based comparison workflow; novelty claims need further evidence and a broader prior-art audit.

## Reproduction and artifacts

The per-requirement source data and analysis are in [`per-requirement-metrics.csv`](per-requirement-metrics.csv) and [`analysis.json`](analysis.json). The service-specific protocols and underlying runs are [`RAITG Task Manager`](../raitg-task-manager-comparison/REPORT.md), [`FastAPI-restful`](../fastapi-restful-confirmation/REPORT.md), and [`same-model amendment`](../../evaluation/FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_1.md), with the completion-limit correction in [`Amendment 2`](../../evaluation/FASTAPI_RESTFUL_PROTOCOL_AMENDMENT_2.md).

```powershell
python evaluation/analyze_raitg_cross_service.py
```

No new model calls are required to reproduce this aggregation. Current cumulative Groq spend is recorded in `results/groq-budget-total.json`; this project's hard shared limit remains $20.
