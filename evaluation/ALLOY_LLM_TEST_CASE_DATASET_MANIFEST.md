# Alloy formal-test dataset and artifact manifest

Source: Cunha and Macedo, “Validating Formal Specifications with LLM-generated Test Cases,” FM 2026, [paper](https://conf.researchr.org/details/fm-2026/fm-2026-research-paper/14/Validating-Formal-Specifications-with-LLM-generated-Test-Cases), [artifact](https://zenodo.org/records/18785526), [repository](https://github.com/haslab/Alloy-LLM-Testing). Retrieved 2026-10-11. Zenodo API metadata reports open access and CC BY 4.0.

- Zenodo archive: 26,231,542 bytes; SHA-256 `66337ecaa1194da479d3e696ded95cd2d9329e32dc22a85c7219317700c7e2f8`.
- Prepared dataset `prepare/results/dataset.json`: SHA-256 `d4261b77165132d2cb947f8b0cd75ca4f068d667b2bd67b78b8cdc612cb7584b`; 4 models, 43 natural-language requirements, 258 target instances.
- AlloyTools JAR: SHA-256 `5b6e8d0c3b6555b9d3fe26063d4a5c663717a55234c2a6158096df1f1eac3b01`.
- License and attribution notice: CC BY 4.0, cite Cunha and Macedo and retain source link.
- The full archive is cached under ignored `data/cache/`; only selected inputs required for replication were extracted. It is not copied into the ReqTest distribution.

## Offline validator check

The artifact's own `analysis/analyze.py` and `alloytools.jar` were run on the archive's published GPT-5 few-shot 3-instance output `gpt-5-2025-08-07_230925_few3.json`. With the required Java 17 runtime and JPype, the analyzer reported 258 generated instances, 252 parsed, 252 satisfiable/in-scope, 250 consistent with earlier requirements, and 246 oracle-valid (95.35%); 37/43 requirements were complete and the aggregate wrong-spec miss rate was 516/4,954 (10.42%). The Zenodo artifact page reports 247 valid (rounded to 96%) for GPT-5 few-shot, so this local rerun differs by one valid instance; no attempt was made to hide or reconcile this discrepancy. Exact analyzer output is in `results/alloy-formal-evaluation/gpt-5-2025-08-07_230925_few3.txt`.
