# TestCase-Eval matched constraint-prompt extension (protocol frozen before scored inference)

Status: protocol was frozen before scored inference; both arms completed generation and sandboxed scoring. This is an external, post-hoc benchmark extension, not a confirmatory test of ReqTest's original contribution.

## Question and comparison

On TestCase-Eval Task 1, does adding an instruction to consider input constraints and boundary cases to the public direct-output prompt change fault coverage and validity of generated Codeforces test inputs? The two conditions are (A) the released Task 1 direct prompt, unchanged, and (B) the same prompt with a preceding instruction to privately identify applicable constraints and boundary/equality cases before producing an input. Both arms return only one complete input in plain text; no explanations are scored. This isolates a prompt-level constraint-reasoning instruction, not a new algorithm or the full ReqTest traceability method. Both conditions use the same ReqTest inference client and model.

## Corpus and selection

Use the 30 preselected public problem IDs recorded in the manifest, stratified by rating tercile from 478 eligible problems with at least two accepted and 15 incorrect submissions in the available supported languages. Sampling seed: 20261012. Use the official Task 1 prompt from the public `Raywithyou/TestCase-Eval-Task1-DO` dataset and the matching problem statements. Generate 20 inputs per problem per condition (1,200 requests total), temperature 1.0, GPT-OSS `reasoning_effort=low`, maximum completion 2,048 tokens. This matches the paper's C@20 budget. The model is Groq `openai/gpt-oss-20b`; no training, fine-tuning, or external provider is used. Internal reasoning may occur, but only the input is requested and saved.

## Budget and stopping

The project ledger is the authoritative cumulative guard and remains hard-capped at $20. The study also has an incremental ceiling of $2.00 above the frozen pre-run project balance. The client must reserve full prompt and 2,048-token completion cost before each call and refuse requests exceeding either ceiling. Save each completed response durably before continuing; resume only missing `(problem_id, condition, sample_index)` tuples. No request is retried after a completed response. If the incremental ceiling is reached, stop and report incomplete arms without comparing unbalanced samples. The currently published Groq GPT-OSS 20B rates are $0.075/M input and $0.30/M output tokens ([official model pricing](https://console.groq.com/docs/model/openai/gpt-oss-20b)); record actual token usage and the resulting ledger balance.

## Outcomes

Primary: Task 1 fault coverage at C@1, C@5, C@10, and C@20, using the official metric definition: a generated input covers a wrong submission when its output differs from the accepted reference output, subject to agreement among accepted submissions. Report per-problem macro averages and paired within-problem differences; preserve invalid-input/model-output and execution failures in denominators according to the official evaluator. Secondary: candidate-input validity/agreement, compile/run failure rate, unique inputs, and incremental inference cost. Never infer validity from model self-report.

## Execution and validation

Do not run the upstream `sandbox.py`. Use a new WSL Debian Bubblewrap runner with user, PID, mount, IPC, UTS, and network namespaces; drop capabilities; clear environment; expose only required read-only runtime/compiler libraries; use a 128 MiB `/tmp`; set CPU/address-space/file-size/file-descriptor limits and wall-clock timeouts. Compilation gets 30 CPU seconds/30 wall seconds and a private writable per-submission directory; execution mounts it read-only, gets a fresh `/tmp`, and is capped at 3 CPU seconds/5 wall seconds. Python/C++ address space is capped at 768 MiB; Java at 1 GiB with a 256 MiB heap. Captured compiler/program output is capped at 1 MiB; mark truncated output as a harness limit and do not count it as a mutant kill. Keep `GROQ_API_KEY` outside the execution environment. Verify accepted-submission agreement before scoring each candidate. Report compiler and runtime failures; do not silently discard. Check the runner's isolation with a harmless probe before any dataset program runs. Local WSL tools: GCC 12.2.0, Oracle Java 21.0.12.1 (`--release 8` for Java 8 sources), Python 3.11.

## Reproducibility and limits

Freeze and hash the selected IDs, source records, prompts, generation outputs, model, parameters, and scripts before scoring. Report repository revisions and local runtime/compiler versions. The HF cards currently contain no license metadata; do not redistribute raw problem/submission records. This benchmark's competitive-programming statements and test-input output differ from industrial software requirements and structured API tests. The extension does not produce or evaluate requirement-to-test trace links and cannot test the full ReqTest method. A positive result would support only a bounded prompt comparison on this corpus, not broad originality or superiority over the research field.

## Reproduction commands

After placing the three revision-pinned Parquet files in the ignored cache directory `data/cache/testcase-eval/`, run:

```powershell
python evaluation/prepare_testcase_eval.py
python evaluation/generate_testcase_eval.py --condition direct
python evaluation/generate_testcase_eval.py --condition traceable
$root = (wsl -d Debian --exec wslpath -a $PWD).Trim()
wsl -d Debian --exec python3 "$root/evaluation/testcase_eval_runner.py" --condition direct
wsl -d Debian --exec python3 "$root/evaluation/testcase_eval_runner.py" --condition traceable
python evaluation/analyze_testcase_eval.py
```

The generation command resumes missing sample indices from its JSONL checkpoint. WSL Debian needs Bubblewrap, Python 3.11, GCC, and Java. The included `--smoke` mode checks sandbox isolation and compiler availability before evaluation.

## Amendment 1 (2026-10-11, before scored generation)

A short unscored API pilot using the model's default reasoning effort returned empty message content because all 2,048 completion tokens were consumed by hidden reasoning. Fifteen completed empty responses (about $0.0101) and one interrupted transport-error record are retained in `default-reasoning-failed-pilot.jsonl` and excluded from all scores. To obtain usable test-input completions, set the documented Groq GPT-OSS `reasoning_effort` to `low` for both conditions; keep temperature, prompt, and output-token limit unchanged. Groq documents `low`, `medium`, and `high` as the GPT-OSS settings ([reasoning API documentation](https://console.groq.com/docs/reasoning)). Both arms use low effort, so this amendment does not introduce an arm difference.

## Amendment 2 (2026-10-11, before corrected scoring rerun)

Audit of the first execution pass found Java 21 compilation failures caused by JVM resource/thread allocation limits. The first score files were discarded for comparison. Before either arm was rescored, the Java compiler/runtime settings were frozen to expose two processors, use SerialGC, and give `javac` a 256 MiB heap. The sandbox probe passed. The corrected environment compiled 6/8 accepted Java 21 sources, 148/151 wrong Java 21 sources, and 152/153 wrong Java 8 sources; residual compile failures remain explicit in diagnostics. Both arms were rerun with identical compilation artifacts and limits. Results and bootstrap intervals are in `results/testcase-eval/analysis.json` and `results/testcase-eval/REPORT.md`. This correction was made without further inference.
