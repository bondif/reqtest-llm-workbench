"""Run the post-hoc four-position matched ASSERT/ReqTest recovery sweep."""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "evaluation/run_assert_recovery_fault.py"
OUT = ROOT / "results/assert-reqtest-recovery-fault"
results = {}
for position in range(1, 5):
    proc = subprocess.run([sys.executable, str(RUNNER), "--failure-index", str(position)],
                          cwd=ROOT, capture_output=True, text=True, check=True)
    results[str(position)] = json.loads(proc.stdout)
    assert results[str(position)]["reqtest"]["final_unique_outputs"] == 4
    assert results[str(position)]["final_persisted_rows"] == 4
    assert results[str(position)]["reqtest"]["requests_total_including_failure"] == 5
    assert results[str(position)]["reqtest"]["holdout_ids"] == ["Q01", "Q02", "Q03", "Q04"]
    assert results[str(position)]["total_generation_calls"] == 5
    assert results[str(position)]["injected_failures"] == 1

report = {"protocol": "ASSERT_REQTEST_RECOVERY_SENSITIVITY_PROTOCOL.md",
          "post_hoc_exploratory": True, "synthetic_only": True,
          "results_by_failure_index": results}
(OUT / "sensitivity-analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
lines = ["# Matched recovery sensitivity across failure positions", "",
         "Post-hoc exploratory four-position sweep using the same requirements and local/in-process synthetic provider substitutes.", "",
         "| Failed call | Tool | Persisted before resume | New outputs on resume | Duplicated successes | Final outputs | First stage |", "|---:|---|---:|---:|---:|---:|---|"]
for position, pair in results.items():
    a = pair["persisted_rows_after_injected_failure"]
    for label, item, persisted, resumed, first_status in [
        ("ASSERT", pair, a, pair["resume_new_count"], "completed with item error" if pair["first_stage_result"]["errored_count"] else "completed"),
        ("ReqTest", pair["reqtest"], pair["reqtest"]["persisted_rows_after_failure"], 4-pair["reqtest"]["persisted_rows_after_failure"], "incomplete"),
    ]:
        lines.append(f"| {position} | {label} | {persisted} | {resumed} | 0 | 4 | {first_status} |")
lines += ["", "Across all positions both tools recovered all four outputs without repeating successful completions. ASSERT's per-item error handling continued after the failed call, so it persisted three successful rows in each first pass and retried one case. ReqTest stopped at the failed call, persisted only the successful prefix, and resumed the failure plus unattempted suffix. This is a narrow behavior distinction for one failure class and four cases, not an overall superiority or novelty result.", "",
          "See the [protocol](../../evaluation/ASSERT_REQTEST_RECOVERY_SENSITIVITY_PROTOCOL.md), [matched-run JSON](sensitivity-analysis.json), and [single-run report](REPORT.md).", ""]
(OUT / "SENSITIVITY_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
