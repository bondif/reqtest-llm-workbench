# REAG public artifact snapshot audit

Audit date: 2026-10-11. This is a source-tree inspection, not a reproduction of REAG's paper results.

## Provenance and method

The public repository at [fanyuuwang/Requirements-Augmented-Generation-for-Trustworthy-Acceptance-Testing-of-LLM-based-Software](https://github.com/fanyuuwang/Requirements-Augmented-Generation-for-Trustworthy-Acceptance-Testing-of-LLM-based-Software) was shallow-cloned and inspected at HEAD `7e312de26c4d254000546adfbe136d168031c66e` (commit dated 2026-02-06). The tracked checkout contained `Readme.md` and four Python files under `source/`: `information_retrieval.py`, `generate_oracle.py`, `calibration.py`, and `agentic_intention_generation.py`. No requirements/pyproject file, data files, or test suite appeared in that checkout.

## Reproducibility observations

- The README lists `source/oracle_generation.py`, but the checkout file is named `source/generate_oracle.py`.
- `information_retrieval.py` imports `tools.icrag`, `tools.reasoning_retrieval`, `tools.escalation_llm`, `tools.single_llm`, and `tools.gpt_inference`; no `tools/` package is present in this snapshot.
- Data and output paths remain literal placeholders such as `PATH_TO_NFR`, `PATH_TO_PERSONA`, and `PATH_TO_RETREIVED_RESULTS`.
- `generate_oracle.py` initializes an OpenAI client with `YOUR_API_KEY`, selects `gpt-5-mini`, and calls the OpenAI Responses API. Other files also contain literal key placeholders.
- A no-inference smoke import (`python -c "import source.information_retrieval"` from the cloned repository root) failed with `ModuleNotFoundError: No module named 'tools'`. Consequently, this checked-out source snapshot is not self-contained or directly runnable as cloned. We did not install dependencies, retrieve the authors' data, contact the authors, or call any model; omitted files may exist elsewhere. The research claims therefore remain those of the paper and were not independently reproduced here.

## Comparison boundary

REAG's paper targets acceptance oracles for stochastic LLM-integrated applications and reports calibrated judgments. ReqTest targets executable tests for conventional APIs/software, preserving requirement traceability and measuring behavior on reference services and mutants. REAG is clear conceptual overlap in requirements-driven test generation/evaluation software and retrieval, while these execution targets and evaluation outcomes differ. No head-to-head performance comparison on shared cases is available, so this audit supports no superiority conclusion.
