# RestTSLLM operational source audit

Audit date: 2026-10-12. This is a focused inspection of public source and saved artifacts, not an installation, runtime, or generation replication.

## Pinned artifact

- Repository: [uffsoftwaretesting/RestTSLLM](https://github.com/uffsoftwaretesting/RestTSLLM)
- Retrieved by shallow clone; HEAD: `4e0a93e55131e18592623bfdd2999e206d540cb4` (commit date 2026-05-14).
- Root license: MIT. Nested API project repositories and their datasets retain their own licenses/terms.
- Repository declares six projects: books-api, hotels-api, restaurants-api, shortener-api, supermarket-api, todo-api. It includes OpenAPI specifications, prompt inputs, per-model generated TSL/test outputs, source projects, and published result PDFs. The checked tree contained 248 `*_result.txt` files (including some empty sample-stage outputs).
- The paper describes a pipeline from OpenAPI to an intermediate Test Specification Language and then xUnit integration tests; it compares models on execution success, coverage, and mutation score. This is direct tool-level prior art for LLM-assisted REST test generation with executable/mutation evaluation, although the inspected input is OpenAPI rather than ReqTest's explicit natural-language business requirements.

## Source observations

At the pinned revision, `llm-processor/modules/llm_processor.py` implements `LLMProcessor.process_many`. It removes the entire configured output directory with `shutil.rmtree` at the start of each batch; then it writes each successful response to a text file. A failed request raises out of the loop. Aggregate metrics are written only after the full batch completes. Thus a restart after interruption deletes completed per-call outputs and begins the batch again. The inspected method has no checkpoint/resume path, retry loop, or request timeout argument.

The runner tracks provider-reported token counts and calculates per-call cost from model configuration after a response. It accumulates the cost in a local variable and logs it after the batch completes. In the inspected execution path there is no durable shared spend ledger, worst-case reservation before transport, or hard cumulative USD preflight cap. This observation is bounded to the pinned source and does not imply those features are absent from every release, fork, or other tool. ReqTest implements durable pre-request reservations and resumed benchmark checkpoints; these are bounded implementation distinctions, not evidence of stronger generated tests or field-wide originality.

Pinned Git blob IDs (source files are unmodified in the fetched checkout):

- `llm-processor/modules/llm_processor.py`: `149030367868928a7f04a4f81a1dcc58f1acf205`
- `llm-processor/modules/file_helper.py`: `a6b9c33345723fa904a1064cb09f82d158d17c7b`
- `README.md`: `4574531d0c0fffb16d06b2078e733568fdef682b`
- `llm-processor/requirements.txt`: `6fd1c3db376376b418b1789289c03e36929ff891`

## Evaluation boundary

No model inference or external network was used in the recovery probe. We exercised the pinned `LLMProcessor.process_many` and ReqTest's actual benchmark CLI on the same three requirement strings with an interruption at request 2. RestTSLLM completed with five calls and repeated its one successful prefix case after the restart deleted the output directory; ReqTest completed with four calls, saved one row before interruption, and requested only the two missing cases on resume. This is one deterministic request-level fault scenario and supports only a bounded recovery-work advantage over this exact RestTSLLM revision. The [protocol outcome](../results/resttsllm-reqtest-recovery-20261012/REPORT.md), [machine artifact](../results/resttsllm-reqtest-recovery-20261012/analysis.json), and [runner](run_resttsllm_recovery_fault.py) preserve the call sequence.

The direct system-level quality task remains related but not identical: RestTSLLM generates tests from OpenAPI through a TSL intermediate representation, while ReqTest's main RESTestBench evaluation conditions tests on natural-language behavior requirements and scores requirement-specific mutants. RestTSLLM's saved artifacts and six APIs are a valuable public secondary-study corpus, but a valid matched quality comparison would require mapping identical behavior requirements and executing both outputs against the same service revisions, dependencies, and fault oracle. We have not performed that experiment. This comparison does not establish test-quality superiority or broad originality; existing ASSERT and RAITG audits also show that recovery itself is not unique across the field.

Primary sources: [SBES 2025 paper/arXiv record](https://arxiv.org/abs/2509.05540), [pinned public repository](https://github.com/uffsoftwaretesting/RestTSLLM/tree/4e0a93e55131e18592623bfdd2999e206d540cb4).

## Supermarket secondary reproduction and Stryker mutation audit (2026-10-12)

The public RestTSLLM supermarket projects and paired generated test suites were built and executed from pinned commit `4e0a93e55131e18592623bfdd2999e206d540cb4`. The original project discovered zero tests. Generated-suite execution found 23 GPT, 32 Claude, 38 DeepSeek, 36 Gemini, 50 Llama, 16 Maritaca, 44 Mixtral, and 47 Qwen tests; Llama had four failures and Qwen five. Running Stryker.NET 5.0.0 with each repository `Advanced` configuration produced paired-app mutation scores from 28.35% (GPT) to 37.11% (DeepSeek), with no timeout/error mutants. Hash verification shows all eight variants have byte-identical 47-file C# APIs and matching project files. Stryker created 258 mutants per run, filtered the same 64 as ignored, and used the same 194-mutant score denominator. These results support a matched model-suite comparison on this target, but they are not a ReqTest comparison. They show executable reproducibility and modest mutation detection, not ReqTest superiority or originality. Full summary and limitations are in [`secondary reproduction report`](../results/resttsllm-supermarket-repro-20261012/REPORT.md) and [`machine-readable counts`](../results/resttsllm-supermarket-repro-20261012/summary.json); runnable scripts are in the same result folder. No LLM inference was used.

