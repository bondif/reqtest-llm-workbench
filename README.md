# ReqTest

ReqTest is an inference only Python workbench for experiments that turn natural language software requirements into test specifications and executable REST API tests. It provides a command line interface, a local browser interface, saved per requirement artifacts, structural evaluation, and a RESTestBench adapter. Structural metrics are proxies; executable tests must also pass on the unmodified service before their fault detection is scored.

This repository is a prepared software release for a SoftwareX article. The manuscript is maintained separately. A public repository URL and release identifier will be added after publication of this directory. The authors do not claim that the prompt strategies or the requirement to test task are new, or that ReqTest generally outperforms prior systems.

## Install and start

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

The full Req2Test corpus and upstream benchmark implementations are **not** redistributed here. Obtain them from their original publishers using the revisions and setup instructions in the relevant protocol. Local environment installations, benchmark clones, temporary outputs, and unpublished review keys were excluded from this source release.

## Evaluation and claims

The main FastAPI comparison, three independent adapted prompt runs, three service RESTestBench synthesis, and four service RAITG comparison are indexed in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). The [evidence analysis](results/evidence-analysis.md) separates structural, reference execution, and mutant outcomes and traces three selected failure cases to saved files. These studies have different tasks and score denominators; do not pool their headline percentages. The adapted APITestGenie prompt is not the complete APITestGenie system. Human authored RESTestBench tests and the published RAITG source grounded artifacts outperform ReqTest in the cited comparisons. See the saved protocols for model settings, samples, deviations, source hashes, and uncertainty calculations.

To run the official RESTestBench execution path, install its upstream benchmark and services separately, then use `reqtest.restestbench:tool` as described in [`integrations/restestbench/README.md`](integrations/restestbench/README.md). That path requires Docker and the benchmark's own dependencies. It is separate from the dependency free offline evaluator.

## License and citation

ReqTest source is MIT licensed. See [`LICENSE`](LICENSE) and [`CITATION.cff`](CITATION.cff). Third party benchmarks and datasets retain their own licenses and should be obtained from their publishers.
