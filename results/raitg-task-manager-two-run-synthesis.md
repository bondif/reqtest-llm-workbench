# Same-model, two-run synthesis for RAITG Task Manager

Date: 2026-10-11. Exploratory hierarchical bootstrap over two independent GPT-OSS generation runs per model, with 40 matched requirements and 54 mutants per run. Confidence intervals resample generation runs and requirements separately. Full values and run paths are in the two JSON files; analysis code is `evaluation/analyze_raitg_multi_run_synthesis.py`.

| Model | Comparison | Mutant-score difference (percentage points) | Hierarchical 95% CI | Interpretation |
|---|---|---:|---:|---|
| GPT-OSS 20B | ReqTest traceable − same-run RAITG source-grounded | +6.34 | +4.35 to +8.38 | Positive on this reused task set |
| GPT-OSS 20B | ReqTest contract − same-run RAITG source-grounded | +7.06 | +4.81 to +9.49 | Positive on this reused task set |
| GPT-OSS 20B | ReqTest traceable − published RAITG source-grounded | −1.20 | −10.30 to +5.76 | No demonstrated advantage |
| GPT-OSS 20B | ReqTest contract − published RAITG source-grounded | −0.49 | −9.35 to +6.48 | No demonstrated advantage |
| GPT-OSS 120B | ReqTest traceable − same-run RAITG source-grounded | +1.78 | −0.56 to +4.33 | No reliable advantage |
| GPT-OSS 120B | ReqTest contract − same-run RAITG source-grounded | +2.38 | −0.23 to +5.05 | No reliable advantage |
| GPT-OSS 120B | ReqTest traceable − published RAITG source-grounded | −1.20 | −10.16 to +6.13 | No demonstrated advantage |
| GPT-OSS 120B | ReqTest contract − published RAITG source-grounded | −0.60 | −8.96 to +6.16 | No demonstrated advantage |

The positive 20B result applies only against fresh runs of the RAITG prompts. It does not translate into an observed advantage over RAITG's fixed published source-grounded tests. At 120B, even the same-run comparisons have intervals crossing zero. This model dependence and comparator dependence are central findings, not evidence of a generally superior ReqTest method.

The hierarchical bootstrap treats run and requirement as separate resampling dimensions, but only two generation runs exist per model, both on one previously used service. The fixed published test suite is repeated as a reference outcome across runs, not as independent published-artifact generations. Therefore these intervals are exploratory and cannot support cross-service generalization or a global novelty claim. No new inference was used for this synthesis; the project ledger remains $6.967191075/$20.

## Machine-readable results

- [GPT-OSS 20B synthesis](raitg-task-manager-20b-two-run-synthesis.json)
- [GPT-OSS 120B synthesis](raitg-task-manager-120b-two-run-synthesis.json)
- [Frozen second 120B repeat protocol](../evaluation/RAITG_TASK_MANAGER_120B_REPEAT2_PROTOCOL.md)
- [Validation log](../evaluation/VALIDATION.md)
