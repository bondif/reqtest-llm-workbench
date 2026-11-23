# ReqTest validation-gated fallback evaluation

Status: exploratory, post-hoc analysis of existing public RESTestBench FastAPI (40 requirements) and NestJS (18 requirements) runs (2026-10-12). It is not confirmatory because the candidate artifacts and their aggregate results were already available before the rule was recorded.

## Frozen selection rule

For each fixed requirement, consider the already-generated ReqTest traceable and contract test suites. Execute each candidate only against the unmutated reference implementation. Select the traceable suite when it passes; otherwise select the contract suite if it passes; otherwise mark the requirement invalid and credit zero kills. Do not use mutant outcomes, golden tests, or the APITestGenie prompt arm to select. Report the same requirement-equal-weighted mutant-kill rate and 40-case valid-suite rate used in the census.

## Software implementation

`reqtest select-fallback` implements this rule for saved RESTestBench arm outputs. It requires complete `generation_manifest.json` and `execution_results.json` files for each arm, checks identical requirement sets and unique valid-run outcomes, copies the chosen source with hashes, and writes `selection.json`. `integrations/restestbench/reqtest_fallback_selected.py` is a no-inference RESTestBench plugin that replays the selected suite so the official executor/evaluator can score the portfolio. If neither candidate passes the reference, it emits a stub that remains a failed case with zero credited kills.

For more than two candidates, `reqtest select-portfolio --run RUN --run RUN ... --service fastapi --out OUT` applies the same rule in the given run priority order. It verifies complete matching requirement sets and precision settings, rejects duplicate/overlapping input/output directories, records hashes for each candidate's config/manifests, and copies the first reference-valid source per requirement. Its output uses the same selection format and replay plugin. It does not inspect mutant outcomes when selecting. A retrospective three-run example and official replay are documented in [`../results/apitestgenie-attempt-fallback/REPORT.md`](../results/apitestgenie-attempt-fallback/REPORT.md).

Example:

```powershell
reqtest select-fallback `
  --traceable-run .\results\traceable-run `
  --contract-run .\results\contract-run `
  --service fastapi `
  --out .\results\fallback-selection

$restestBench = "C:\path\to\RESTestBench"
Copy-Item .\integrations\restestbench\reqtest_fallback_selected.py `
  (Join-Path $restestBench "tools\reqtest_fallback_selected.py")
$env:REQTEST_FALLBACK_SELECTION = (Resolve-Path .\results\fallback-selection\selection.json).Path
python (Join-Path $restestBench "scripts\run_mutation_benchmark.py") `
  --tool reqtest_fallback_selected --service fastapi --phase all
```

The saved cross-service selections can be regenerated from the pre-existing arms with their recorded configurations:

```powershell
reqtest select-fallback `
  --traceable-run .\results\restestbench-fastapi-unscored-40\reqtest_traceable20 `
  --contract-run .\results\restestbench-fastapi-unscored-40\reqtest_contract20 `
  --service fastapi --out .\results\validation-gated-fallback-fastapi-40-rebuilt
```

## Official replay verification

On 2026-10-12, the FastAPI selection was replayed through the official RESTestBench generation, execution, and evaluation phases using the documented WSL host-run service path. The pinned service source, requirement data, mutations, executor, and evaluator were used; only the Docker-managed database/application lifecycle was replaced with local PostgreSQL and Uvicorn. The run used no inference. The fail-closed checker passed, and a separate case-level audit verified the 40 generated source hashes, all 40 reference pass/fail outcomes, and all 40 mutant-kill sets against the previously saved selected arms.

The replay scored 38/40 reference-valid suites, killed 84/91 listed mutants, and reached a 92.5% requirement-equal-weighted kill rate. The paired fallback-minus-traceable difference was +2.5 percentage points (requirement bootstrap 95% interval [0.0, +7.5]). Five mutants were skipped by the benchmark runner. Because the requirement set and source candidates had already been examined, this verifies that the selector/replay software reproduces its retrospective analysis; it is not a prospective test of superiority. See [`official replay audit`](../results/validation-gated-fallback-official-replay.md), the machine-readable [case-level results](../results/validation-gated-fallback-official-replay.json), and the [replay command](../integrations/restestbench/run_validation_gated_fallback_replay.sh).

## Scope

This is an offline composition analysis of same-model Groq `openai/gpt-oss-20b` contract and traceable arms on existing RESTestBench FastAPI (40 requirements, 91 mutants), NestJS (18 requirements, 39 mutants), and TodoApp (14 requirements, 22 mutants) paired samples. It reuses `results/restestbench-fastapi-unscored-40-summary.json`, `results/restestbench-nestjs-holdout-18-summary.json`, and `results/restestbench-todoapp-comparison-14-summary.json`; no additional inference or benchmark execution occurs. These requirement sets already had outputs, so this is retrospective, not held-out prospective validation. A new generation should be evaluated with the replay adapter and compared to prior execution-feedback/repair systems.
