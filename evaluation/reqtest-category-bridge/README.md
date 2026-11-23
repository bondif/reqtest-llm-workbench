# ReqTest REST API mutant bridge

This small .NET test project starts the pinned RestTSLLM Supermarket API in-process, then runs the preserved ReqTest-generated Python/pytest test against it. Stryker mutates only the API's `CategoryService.cs`. The committed generated test needs no Groq key or new inference call.

## Requirements

- Python 3 with `pytest` and `requests` available to the current user.
- .NET 8 SDK/runtime for the API and bridge, plus Stryker.NET 5.0.0. Stryker.NET 5 itself runs on .NET 10, so use an SDK installation that includes .NET 8 and ASP.NET Core 8 runtimes as well.
- The public RestTSLLM Supermarket API source cached at `data/cache/resttsllm/projects/supermarket-api`.

## Run

From the repository root in PowerShell:

```powershell
.\evaluation\reproduce_resttsllm_category_slice.ps1 -SkipPublishedSuites
```

The full comparison reruns the six reference-valid published suites and this ReqTest suite:

```powershell
.\evaluation\reproduce_resttsllm_category_slice.ps1
```

Pass explicit executable paths when .NET or Stryker is not on `PATH`; `-PublishedModels gpt,gemini` selects a subset of published suites. The script runs an unchanged-reference test gate before each Stryker analysis and stops if a reference suite fails. Original reports in `results/reqtest-resttsllm-category-slice-20261012/raw` are left intact; fresh Stryker output is written beside each test project.

The ReqTest test and its Stryker status vector were independently rerun from the workspace: reference 1/1 passed, score 9/20 (45%), with an identical per-mutant status vector to the preserved primary report. The GPT comparator was also rerun from the workspace: reference 23/23 passed, score 7/20 (35%), identical per-mutant status vector.
