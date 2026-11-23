# Four-service matched comparison with RAITG v5

## Design and outcome

This post-hoc aggregation covers all 172 natural-language requirements and 293 frozen mutants in the public RAITG v5 corpus: FastAPI Task Manager (40/54), FastAPI-restful (40/46), httpbin (49/161), and Flaskr (43/32). All four systems come from the same RAITG benchmark release, so the service-stratified bootstrap describes requirement variation inside these services; it does not estimate variation across independent projects. The two newly scored apps were selected after the Task Manager and FastAPI-restful findings were known.

ReqTest traceable was compared on all four apps. The two new apps were scored with its inference-only traceable strategy because Flaskr has no OpenAPI specification; ReqTest contract remains a two-service result and is not included in the four-service contrasts. Same-model RAITG requirement-only and source-grounded runs used Groq GPT-OSS 20B, temperature zero, official v5 prompts/parser/verifier, and at most one repair. RAITG's published requirement-only and source-grounded outputs were independently scored in the same local harness. Each test was first executed alone on the unmodified service. A test failing there was excluded from mutation execution and received zero requirement-level score. Full per-requirement scores divide named mutant kills by every listed mutant for that app.

The primary metric is the mean requirement-level fraction of all app mutants killed, with equal weight for each of the four apps. The bootstrap resamples requirements within each app (10,000 replicates; seed 20261010) and then averages the four app means equally. Intervals are descriptive percentile 95% intervals; they are not adjusted for multiple comparisons.

On the two new apps, ReqTest produced 91 usable generation records of 92; Flaskr `R-FLASKR-025` ended with a tool error after its one regeneration attempt and is counted as invalid. The official same-model RAITG generation ended with one missing executable in each arm on httpbin and one missing executable in the requirement-only arm plus two in the source-grounded arm on Flaskr. Those are scored as invalid as well. The per-requirement generation logs include the error and missing-source cases.

| Comparison (ReqTest traceable minus RAITG) | Mean score difference | 95% bootstrap CI | Valid-on-original difference | 95% bootstrap CI | Requirement wins / ties / losses |
|---|---:|---:|---:|---:|---:|
| Same-model requirement-only | **+1.89 pp** | +1.32 to +2.47 pp | **+32.79 pp** | +26.83 to +38.94 pp | 42 / 129 / 1 |
| Same-model source-grounded | **+1.86 pp** | +1.33 to +2.40 pp | **+32.79 pp** | +26.92 to +39.07 pp | 41 / 131 / 0 |
| Published source-grounded | −1.20 pp | −3.56 to +0.67 pp | −7.63 pp | −15.53 to +0.35 pp | 29 / 107 / 36 |

App-level valid-on-original and total mutant outcomes show why neither side should be generalized from the matched-model contrast alone:

| Service | ReqTest traceable valid / mutants killed | Same-model RAITG source-grounded valid / mutants killed | Published RAITG source-grounded valid / mutants killed |
|---|---:|---:|---:|
| FastAPI Task Manager | 30/40; 22/54 | 2/40; 5/54 | 29/40; 53/54 |
| FastAPI-restful | 5/40; 1/46 | 0/40; 1/46 | 9/40; 11/46 |
| httpbin | 17/49; 35/161 | 0/49; 0/161 | 26/49; 52/161 |
| Flaskr | 6/43; 8/32 | 0/43; 3/32 | 8/43; 19/32 |

The Flaskr same-model arms' three kills are process-level outcomes that cannot be attributed to passing requirement tests; they contribute zero to the requirement-level score. More generally, the table's raw killed-mutant totals may include process-level failures, whereas the bootstrap score counts only failures attributed to a named requirement test.

## Interpretation and limits

Across these four public services, ReqTest traceable outperformed the exact same-model RAITG pipeline under the selected configuration. The estimated difference is heavily influenced by RAITG same-model validity failures: both same-model prompt arms passed no original-service tests on httpbin or Flaskr. Those are results from these generations, not proof that RAITG as a system is weaker. The published source-grounded tests are not beaten: the four-service score interval includes zero, and ReqTest loses on the unadjusted point estimate. The Task Manager published source-grounded result (53/54 mutants killed) is a substantial counterexample.

Therefore this extension supports a narrow, matched empirical advantage over the same-model RAITG prompt pipeline on this corpus. It does not establish superiority over RAITG's published system, general test quality, or global originality. All four apps belong to one benchmark release; the added apps are post hoc; there is one model and one generation per requirement; no independent human ratings or repeated seeds were collected; and the related-work search is not exhaustive. The separate RESTestBench results also include settings where golden tests outperform ReqTest. Do not describe the result as field-wide superiority.

## Artifacts and reproduction

- [`analysis.json`](analysis.json): full arm summaries and bootstrap contrasts.
- [`per-requirement-metrics.csv`](per-requirement-metrics.csv): all 172 requirements and six available arms (the contract arm is available only on the original two services).
- [`../raitg-remaining-apps/summary.json`](../raitg-remaining-apps/summary.json): app-level execution and mutant outcomes for httpbin and Flaskr.
- [`../raitg-remaining-apps/generation-cost.json`](../raitg-remaining-apps/generation-cost.json): provider, model, extension cost, and frozen limits.
- [`../../evaluation/RAITG_REMAINING_APPS_PROTOCOL.md`](../../evaluation/RAITG_REMAINING_APPS_PROTOCOL.md): frozen post-hoc protocol.

The RAITG source checkout and four-app harness must be prepared as described in the earlier [FastAPI-restful report](../fastapi-restful-confirmation/REPORT.md). Install [`requirements-raitg-four-apps.txt`](../../evaluation/requirements-raitg-four-apps.txt) in a dedicated environment. To reproduce this extension:

```powershell
python evaluation/run_raitg_remaining_apps.py generate
python evaluation/run_raitg_remaining_apps.py score
python evaluation/analyze_raitg_four_services.py
```

Generation uses only Groq `openai/gpt-oss-20b` and obeys the $2.00 incremental model cap plus the shared $20 project cap. Scoring and analysis make no model calls. The shared project ledger records cumulative inference spend across this workspace.
