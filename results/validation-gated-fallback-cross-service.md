# Validation-gated fallback: cross-service exploratory analysis

Selection rule: choose traceable if it passes on the valid service; otherwise choose contract if it passes; otherwise score zero. Mutant outcomes do not influence selection. Both analyses reuse prior generated artifacts and are post-hoc.

| Service | Selected traceable | Contract fallback | Neither valid | Valid rate | Requirement-equal-weighted kills | Pooled mutants killed | Fallback − traceable (95% paired CI) |
|---|---:|---:|---:|---:|---:|---:|---:|
| RESTestBench FastAPI | 37/40 | 1/40 | 2/40 | 95.0% | 92.5% | 84/91 (92.3%) | +2.5% [+0.0%, +7.5%] |
| RESTestBench NestJS | 9/18 | 2/18 | 7/18 | 61.1% | 61.1% | 21/39 (53.8%) | +11.1% [+0.0%, +27.8%] |
| RESTestBench TodoApp | 11/14 | 2/14 | 1/14 | 92.9% | 92.9% | 20/22 (90.9%) | +14.3% [+0.0%, +35.7%] |

On FastAPI, the fallback selects one contract suite missed by traceable, raising the primary score 90.0% to 92.5%. On TodoApp, it selects three contract suites where traceable failed, raising primary performance over either single strategy. NestJS remains weak. All outcomes are separate by service and all paired intervals touch or include zero; these artifacts were previously available, so no confirmatory causal claim follows.

The per-requirement output and input hashes are in `validation-gated-fallback-cross-service.json`; the rule is in `evaluation/REQTEST_VALIDATION_GATED_FALLBACK_PROTOCOL.md`. The executable selector produced replayable artifacts at [`FastAPI`](validation-gated-fallback-fastapi-40/selection.json), [`NestJS`](validation-gated-fallback-nestjs-18/selection.json), and [`TodoApp`](validation-gated-fallback-todoapp-14/selection.json). A host-run replay of FastAPI through all official RESTestBench phases passed the checker and reproduced all 40 source files, reference outcomes, and mutant-kill sets against the selected prior arms; details are in the [official replay audit](validation-gated-fallback-official-replay.md). These remain previously evaluated cases, not a prospective holdout; a new run and comparison with execution-feedback tools remain necessary before claiming workflow superiority or originality.
