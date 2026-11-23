# APITestGenie prompt comparison: loopback amendment

Frozen 2026-10-12 before the corrected 40-case rerun. This amendment changes only the loopback host embedded in generated tests; it retains the frozen sample, model, prompt condition, attempt count, evaluator, timeouts, primary metric, bootstrap settings, and $1 arm cap from [`APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md`](APITESTGENIE_RESTESTBENCH_FASTAPI_40_PROTOCOL.md).

## Reason for amendment

The first completed APITestGenie-prompt-derived host run used `http://localhost:8000` in generated test source because the RESTestBench adapter passed that service URL through verbatim. The saved ReqTest traceable and golden suites use `http://127.0.0.1:8000`. A post-run request diagnostic against the WSL-hosted FastAPI service from Windows measured 10.04 seconds for `localhost` versus 0.033 seconds for `127.0.0.1`. This difference can consume the 60-second test timeout across multi-request scenarios and confound condition comparisons. Therefore the v3 prompt arm is retained as a pilot but excluded from the corrected head-to-head estimate.

## Frozen rerun

- Use the exact same 40 requirement IDs and 91 mutants from the hashed sample manifest.
- Keep Groq `openai/gpt-oss-20b`, temperature 0, one generation per requirement, no RAG, no retry, and the existing adapted APITestGenie public prompt structure.
- Normalize the RESTestBench `localhost` service URL to `127.0.0.1` in the generated test prompt and OpenAPI server field. This matches the host route used by the saved ReqTest and golden conditions.
- Run through the same pinned RESTestBench generator, executor, evaluator, timeout patch, and validated WSL PostgreSQL/Uvicorn lifecycle. Save to a new output directory (`results/apitestgenie-prompt-fastapi-40-host-v4/`); never overwrite v3.
- Keep every generation/valid-service failure in the 40-requirement denominator and award zero mutant kills to a suite that fails on the pristine service.
- Apply the original requirement-equal-weighted kill-rate outcome, 10,000 paired requirement bootstrap resamples, seed 20261012, and original decision rule. Report pooled RESTestBench score, valid-suite rate, conditional kill rate, skipped executions, total inference cost, and latency as secondary descriptors.
- Check the shared Groq project ledger before inference and enforce the existing $20 project cap plus $1 arm cap. Do not proceed if the ledger cannot reserve the call.

## Interpretation boundary

The loopback correction removes a host-route disparity; it does not make the prompt adaptation equivalent to APITestGenie's published full system. It remains one attempt, no RAG on this small specification, Python/pytest adaptation, and Groq GPT-OSS 20B. Label the corrected result as an adapted-prompt comparison. The complete APITestGenie article reports three independent attempts per requirement and manual semantic-validity assessment; a separate three-attempt evaluation would be required before using its results as a stronger approximation of that system.
