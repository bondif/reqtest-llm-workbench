# ReqTest

**Release v0.2.0** adds [inspection thresholds by application and omitted requirement](results/candidate-analysis/README.md#how-the-inspection-threshold-depends-on-the-service). The analysis uses the existing Qwen runs. The original scores and generated suites are unchanged. See the [reproduction map](REPRODUCIBILITY.md) for commands and [CITATION.cff](CITATION.cff) for citation metadata.

ReqTest is an inference-only Python workbench for experiments that turn natural language software requirements into test specifications and executable REST API tests. It provides a command line interface, a local browser interface, saved per requirement artifacts, structural evaluation, and a RESTestBench adapter. Structural metrics are proxies; executable tests must also pass on the unmodified service before their fault detection is scored.

The software supports research on diagnostic evaluation of generated requirements tests. The manuscript is maintained separately. The workbench records where evidence changes between source structure, reference execution, assertion execution and attributable fault detection. The saved results include both favorable and unfavorable prompt comparisons.

## Comparison by scoring rule

The [candidate analysis](results/candidate-analysis/README.md) separates model choice from pooled results and shows how limiting inspection of rejected files affects expected detections under recorded, isolated and screened outcomes. It includes the failing assertions, isolation outcomes and automatic checks for 47 additional pairs.

The [service comparisons and isolated replay](results/scoring-sensitivity/README.md) show how prompt ordering varies by service and which additional detections survive a fresh start. The [extended evidence](results/extensions/README.md) shows how accepting a complete suite or crediting passing tests within it changes prompt comparisons. It includes a controlled fixture experiment, 32 additional requirements on two stateful services with Qwen, an extra message field fault and a file level RAITG audit. Use the [reproduction map](REPRODUCIBILITY.md) for offline analysis.

## Diagnostic evaluation

Inspect generated Python and a previously recorded pytest result without inference:

~~~bash
reqtest diagnose test_api.py --requirement-id F1 --pytest-output pytest.txt --returncode 0
~~~

The strict gate requires valid Python, a recorded passing test, successful exit, and absence of failures, errors or unexpected successes. Add --strict to the saved candidate selection commands to use it. The historical gate remains available for exact replay of earlier studies.

The [prospective diagnostic study](evaluation/prospective/README.md) freezes two public API tutorial services, eight intents, two wordings, four matched prompt conditions, two Groq models, and three calls per condition. It records execution of assertion sites and fault outcomes on the same artifacts. The [legacy diagnostic audit](results/legacy-diagnostic-audit.json) systematically reclassifies 330 earlier generated suites. These studies make the distinction between structural compliance and execution empirically inspectable.

The [supplementary evidence](results/supplementary-evidence/README.md) includes the matched-test sensitivity replay, paired exact sign-flip checks, mixed-effects estimates, automated audit classifications, and commands to reconstruct the paper's tabular data and figures.

## Install and start

The [online documentation](https://bondif.github.io/reqtest-llm-workbench-docs/) includes installation, browser and command line guides, architecture, benchmark protocols, and reproducibility instructions.

Python 3.10 or newer is required. The core package has no mandatory runtime dependencies.

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
reqtest --help
reqtest-ui
```

The UI opens locally at `http://127.0.0.1:8765`. It includes four original synthetic requirements in `data/cache/req2test-demo.json` and four saved mock generation outputs in `data/cache/mock_traceable.jsonl`. These are for trying the interface and the offline evaluator; they are not evidence of test effectiveness. To launch without opening a browser, run `reqtest-ui --no-browser`.

An offline command requires no model access:

```bash
reqtest evaluate data/cache/mock_traceable.jsonl --out results/demo.evaluation.json
```

Open the Evaluation view to inspect the saved output and its report. The Requirements view can load the synthetic dataset. For real generation, set `GROQ_API_KEY` in your environment and use the Generate view or `reqtest generate --help`. The inference client uses the configured endpoint and records model settings and provider usage. No model weights are trained or changed.

## Repository contents

| Path | Contents |
| --- | --- |
| [`reqtest/`](reqtest/) | Package, CLI, local UI, prompts, scoring, and RESTestBench adapter |
| [`tests/`](tests/) | Automated tests, including UI and offline evaluation checks |
| [`evaluation/`](evaluation/) | Study protocols, analysis scripts, and claim audits |
| [`integrations/restestbench/`](integrations/restestbench/) | Project owned benchmark wrappers and recorded patches |
| [`results/`](results/) | Selected saved artifacts and machine readable results for the paper and its sensitivity analyses |
| [`data/cache/`](data/cache/) | Original synthetic demonstration data only |

The full Req2Test corpus and upstream benchmark implementations are **not** redistributed here. Obtain them from their original publishers using the revisions and setup instructions in the relevant protocol. Local environment installations, benchmark clones, and temporary outputs were excluded from this source release. The public unlabeled review packets and separate keys are included for reproducibility; withhold the keys from reviewers during rating.

## Evaluation and claims

The main FastAPI comparison, three independent adapted prompt runs, three service RESTestBench synthesis, and four service RAITG comparison are indexed in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). The [evidence analysis](results/evidence-analysis.md) separates structural, reference execution, and mutant outcomes and traces three selected failure cases to saved files. These studies have different tasks and score denominators; do not pool their headline percentages. The adapted APITestGenie prompt is not the complete APITestGenie system. Human authored RESTestBench tests and the published RAITG source grounded artifacts outperform ReqTest in the cited comparisons. See the saved protocols for model settings, samples, deviations, source hashes, and uncertainty calculations.

To run the official RESTestBench execution path, install its upstream benchmark and services separately, then use `reqtest.restestbench:tool` as described in [`integrations/restestbench/README.md`](integrations/restestbench/README.md). That path requires Docker and the benchmark's own dependencies. It is separate from the dependency free offline evaluator.

## License and citation

ReqTest source is MIT licensed. See [`LICENSE`](LICENSE) and [`CITATION.cff`](CITATION.cff). Third party benchmarks and datasets retain their own licenses and should be obtained from their publishers.
