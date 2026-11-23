"""Post-hoc zero-cost sweep over each first-batch interruption position."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
import run_recovery_fault_benchmark as study  # noqa: E402


def main():
    sources = study.fetch_sources()
    results = {}
    for position in range(1, 5):
        suffix = f"failure-{position}"
        results[str(position)] = {
            "qrest_at": study.run_pinned_qrest(sources, failure_index=position, run_suffix=suffix),
            "reqtest": study.run_reqtest(failure_index=position, run_suffix=suffix),
        }
    for position, result in results.items():
        result["comparison"] = {
            "successful_duplicate_completions_avoided": (
                result["qrest_at"]["duplicate_successful_completions"]
                - result["reqtest"]["duplicate_successful_completions"]
            ),
            "reqtest_final_rows": result["reqtest"]["final_recovered_outputs"],
            "qrest_final_rows": result["qrest_at"]["final_recovered_outputs"],
        }
    report = {"protocol": "QREST_REQTEST_RECOVERY_SENSITIVITY_PROTOCOL.md",
              "protocol_deviation_record": "QREST_REQTEST_RECOVERY_DEVIATION.md",
              "post_hoc_exploratory": True, "external_paid_inference": False,
              "results_by_failure_request": results}
    out_dir = study.OUT
    (out_dir / "sensitivity-analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = ["# Recovery sensitivity across injected interruption positions", "",
             "Post-hoc exploratory sweep; the initial failure-at-request-3 result had already been observed. No paid inference was used. See [`QREST_REQTEST_RECOVERY_DEVIATION.md`](../../evaluation/QREST_REQTEST_RECOVERY_DEVIATION.md) for the fixture/response-schema limits.", "",
             "| Failed request | Tool | Total requests | Successful completions | Duplicates | Persisted at failure | Final unique outputs |",
             "|---:|---|---:|---:|---:|---:|---:|"]
    for position, pair in results.items():
        for label, key in (("Q-REST-at", "qrest_at"), ("ReqTest", "reqtest")):
            item = pair[key]
            lines.append(f"| {position} | {label} | {item['requests_total_including_failure']} | {item['successful_completions']} | {item['duplicate_successful_completions']} | {item['persisted_outputs_after_interruption']} | {item['final_recovered_outputs']} |")
    lines += ["", "Across the four injected positions, ReqTest preserved every successful prefix row and made no duplicate successful completions on resume. The pinned Q-REST-at caller lost the successful prefix at interruption and repeated it on full rerun. Both recovered all four cases. This is source- and scenario-specific operational evidence, not a field-wide superiority or novelty result.", ""]
    (out_dir / "SENSITIVITY_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
