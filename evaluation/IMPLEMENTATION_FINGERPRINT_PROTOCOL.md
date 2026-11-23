# Benchmark implementation-fingerprint check

Date: 2026-10-12. This check evaluates whether ReqTest refuses benchmark checkpoints after its own source/prompt code changes.

## Protocol

The test creates a temporary ReqTest-like package containing one Python prompt module, calculates `_implementation_sha256`, changes only the prompt string, and recalculates the digest. It then passes otherwise identical resume metadata to `_validate_resume_metadata`, changing only `implementation_sha256`. No provider call is made. The production digest walks every `.py` file under the package, sorts by relative path, and hashes relative paths plus file bytes.

Run `python evaluation/evaluate_implementation_fingerprint.py`. The result is written to `results/implementation-fingerprint-evaluation/analysis.json`. Regression coverage is `tests/test_partial_benchmark.py::test_implementation_fingerprint_changes_when_package_source_changes`; `tests/test_partial_benchmark.py::test_benchmark_resume_generates_only_missing_cases_and_marks_recovered` also exercises compatible resume after including the fingerprint.

## Outcome and scope

The synthetic prompt change produced different implementation fingerprints; ReqTest rejected resume with `checkpoint setting 'implementation_sha256' is missing or differs`. This reduces the chance that an incomplete benchmark silently crosses a generator-code change. It also invalidates checkpoints after any packaged Python-source change, including changes that might not affect that run's output. The check does not prove all runtime dependencies, provider/model versions, or external assets are captured, and it is not a comparison against every prior tool's code-version invalidation behavior. It supports a reproducibility safeguard, not generated-test quality or method originality.
