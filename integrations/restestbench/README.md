# RESTestBench adapter

ReqTest implements the benchmark's documented non-interactive Python test-generator interface in `reqtest.restestbench`. RESTestBench dynamically imports plugins from its `tools/` directory; this shim exposes the ReqTest tool through that interface.

1. Install this project into the Python environment used by RESTestBench: from the ReqTest repository root, run `python -m pip install -e .`.
2. Copy `integrations/restestbench/reqtest_adapter.py` from this project to `<RESTestBench>/tools/reqtest_adapter.py`.
3. The checked-out RESTestBench revision has a test-execution timeout that is not connected to its CLI `--timeout` option. The included patch wires through the configured timeout and kills/reaps the full subprocess tree (including pytest descendants) on timeout; without this, orphan test processes can contaminate later mutant runs. Apply the included patch from the RESTestBench checkout: `git apply "<path-to-reqtest-project>/integrations/restestbench/restestbench-timeout.patch"`.
4. Set `GROQ_API_KEY` in the environment, then run from the RESTestBench checkout:

```powershell
$env:REQTEST_MODEL = "openai/gpt-oss-120b"
$env:REQTEST_STRATEGY = "traceable"
python scripts/run_mutation_benchmark.py --tool reqtest_adapter --service fastapi -r 1 --timeout 180
```

The upstream runner can exit with status 0 when a service was skipped and no result manifest was produced. Before analyzing results, validate the per-tool output directory with this project's fail-closed checker (requires Python standard library only):

```powershell
python <ReqTest-repository>/integrations/restestbench/check_run.py ./results/<run-name>/reqtest_adapter --services fastapi
```

For multi-service runs, list every expected service. The checker requires nonempty generation, execution, and evaluation artifacts by default; use `--phases generate` for an intentional generation-only run. An absent, malformed, or empty output is a failed evaluation regardless of the upstream process exit code.

Use the same model and requirement/precision setting for each prompt condition. For RAG, set `REQTEST_RAG_CORPUS` to a JSONL file containing only training examples with string fields `requirement` and `reference_test`; exclude every evaluation requirement and its paired reference. The official benchmark runner requires Docker. The adapter's default maximum spend is $20 per configured ledger; set `REQTEST_BUDGET_LEDGER` to the same absolute file across working directories to carry cumulative reported usage.

## Same-model RESTestBench single-step comparison

For an exploratory comparison with RESTestBench's single-step prompting approach, add the model entry in `groq-single-step-model.json` to the `models` object in `tools/single_step_tool/llm_config.json`, apply `groq-single-step-token-cap.patch`, and set `GROQ_BASE_URL=https://api.groq.com/openai/v1` in the process environment. Run `python scripts/run_mutation_benchmark.py --tool single_step_tool.groqoss120b --service fastapi -r 1 --timeout 180` and the same command with `-r 2 3 4 5` and a separate output directory. The overlay pins the same Groq model, temperature 0, published model prices, and an 8,192-token output ceiling as ReqTest. This changes only a local RESTestBench checkout; install its `langchain-openai` and `python-dotenv` requirements first. Record the benchmark's reported token usage/cost separately and include it in the shared spend total. It re-runs the benchmark's baseline prompt with a new provider/model configuration, not the model configuration or results reported in the RESTestBench paper.

## Recorded NestJS pilot

The reproducible six-requirement sample (IDs 3, 9, 10, 13, 23, 25; seed 20261010) and its raw outputs are saved in `results/restestbench-nestjs-seeded6/` in the ReqTest project. Its comparison JSON aggregates the raw per-execution logs because RESTestBench's derived evaluation files conflict with the raw runs for ReqTest and the single-step comparator.
