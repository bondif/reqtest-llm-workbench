# HTTP bridge correction for RAITG Qwen scoring

Recorded 2026-10-12 after the earlier analyses were completed. The generated sources, requirements, model outputs, mutants, and inference costs did not change. This is a scoring-harness correction and post-hoc reanalysis.

## Defect and correction

Failure triage found that 38 initially failed ReqTest cases reported `Client cannot provide both 'json' and 'data'`. The in-process bridge from Python `requests` to Flask's test client forwarded both keyword names when one or both values were `None`; ordinary `requests` calls include those defaults. Published RAITG tests often call Flask's client directly, so the bridge defect could penalize ReqTest disproportionately. The two service harnesses now remove `None` keyword values before forwarding. A spot check confirmed HTTPBin's generated test proceeded through its POST, PUT, PATCH, and DELETE checks and then failed on its substantive HEAD expectation; Flaskr's generated registration test reached a service 400 response instead of the adapter exception.

The earlier corrected-script-validity tables are preserved under `results/raitg-qwen38-sensitivity/superseded-bridge-v1/` and `results/raitg-qwen38-repair-exploratory/superseded-bridge-v1/`; they must not be cited as the current scores. All Qwen and published RAITG arms were rescored with the revised harness and the frozen 193 mutants. The repair portfolio was reselected only among cases whose original test failed under the revised harness, using unchanged-service execution and no mutant feedback. No additional LLM inference was made for this correction.

## Intermediate interpretation

The figures in this section document the intermediate `None`-argument correction. The cookie handling correction and final tables below supersede them.

ReqTest Qwen traceable now passes 29/92 requirements (22 HTTPBin, 7 Flaskr); the conservative repair portfolio passes 34/92 (26 HTTPBin, 8 Flaskr). The corresponding equal-service effective mutation scores are 0.00680 and 0.00850. The same-model RAITG requirement-only arm remains at 10/92 valid and 0.00297; published RAITG requirement-only and full-context references remain at 0.03300 and 0.02501. The repair improvement over original ReqTest remains an exploratory +0.00169 effective score. Both published references retain higher scores.

The bridge is an in-process approximation of HTTP behavior; it does not prove that every request feature matches a networked deployment. The repair calls were prompted with diagnostics from the earlier bridge, so the repair result is especially exploratory. The source files for both frozen SUTs were verified against the scoring manifest after execution. This correction does not establish software originality or general superiority.

## Cookie handling correction and final tables

Further failure triage found that the bridge did not forward a nonempty `cookies=` request argument and did not populate `requests.Response.cookies` from `Set-Cookie`. The HTTPBin requirement-29 and requirement-30 generated tests both passed the unmodified service after those request and response conversions were added. The preceding `None`-only bridge tables are retained under `superseded-bridge-v2-none-only/` in both study result directories. All four original sensitivity arms and the repaired portfolio were rescored again with the same frozen inputs and no new inference.

The current ReqTest Qwen traceable output passes **31/92** requirements (24 HTTPBin, 7 Flaskr) with equal-service effective mutation score **0.00693**. The five selected repairs bring it to **36/92** (28 HTTPBin, 8 Flaskr) and **0.00862**. The same-model RAITG requirement-only arm remains **10/92** and **0.00297**; published requirement-only and full-context references remain **0.03300** and **0.02501**. Under the corrected bridge, one case with an uncertain repair request can pass as its original generated test; the provider reservation remains unresolved and the repair request is still an error. The earlier statement that every provider error was an invalid test applies only to the superseded harness results.
