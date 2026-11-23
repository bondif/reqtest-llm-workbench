import json
from pathlib import Path

import pytest

from evaluation.analyze_ghl_repeatability import analyze, paired_differences, read_report

DATASET_SHA = "62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81"


def _report(path, language, arm, run, offset=0.0):
    items = []
    for index in range(200):
        metrics = {
            "reference_token_f1": index / 200 + offset,
            "evidence_support": 0.2,
            "schema_valid_rate": 1.0,
            "latency_seconds": 2.0,
        }
        items.append({
            "id": f"{language}-{index}",
            "requirement": f"requirement {index}",
            "reference_test": f"reference {index}",
            "metrics": metrics,
            "meta": {"estimated_cost_usd": 0.001},
        })
    payload = {
        "metadata": {"language": language, "strategy": arm, "seed": 29,
                     "dataset_sha256": DATASET_SHA, "model": "openai/gpt-oss-120b via Groq",
                     "run": run},
        "summary": {"reference_token_f1": sum(x["metrics"]["reference_token_f1"] for x in items) / 200},
        "items": items,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_paired_differences_requires_same_ids_and_sources():
    a = {"a": {"requirement": "r", "reference_test": "t", "metrics": {"x": .2}}}
    b = {"a": {"requirement": "r", "reference_test": "t", "metrics": {"x": .5}}}
    assert paired_differences(a, b, "x") == pytest.approx([.3])
    with pytest.raises(ValueError, match="ID sets differ"):
        paired_differences(a, {}, "x")
    b["a"]["reference_test"] = "other"
    with pytest.raises(ValueError, match="differs"):
        paired_differences(a, b, "x")


def test_read_report_rejects_wrong_dataset_or_case_count(tmp_path):
    path = tmp_path / "report.json"
    _report(path, "java", "traceable", "run1")
    assert len(read_report(path, "java", "traceable")[1]) == 200
    report = json.loads(path.read_text(encoding="utf-8"))
    report["metadata"]["dataset_sha256"] = "wrong"
    path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(ValueError, match="metadata"):
        read_report(path, "java", "traceable")


def test_two_run_analyzer_resamples_and_preserves_run_direction(tmp_path):
    root = tmp_path / "results"
    for run_name, run_dir in (("run1", "req2test-expanded-200"), ("run2", "ghl-repeat2")):
        for language in ("java", "php"):
            for arm in ("traceable", "rag", "ghl"):
                path = (root / run_dir / language / f"{arm}.evaluation.json" if run_name == "run2"
                        else root / f"req2test-expanded-200-{language}" / f"{arm}.evaluation.json")
                offset = {"traceable": 0.0, "rag": .1, "ghl": .05}[arm] + (.01 if run_name == "run2" else 0.0)
                _report(path, language, arm, run_name, offset)
    result = analyze(root, replicates=100, seed=4)
    comp = result["condition_comparisons"]["ghl_minus_rag"]["two_run_hierarchical"]["reference_token_f1"]
    assert comp["two_run_mean"] == pytest.approx(-.05)
    assert comp["direction_consistent"] is True
    assert result["within_condition_repeatability_reference_f1"]["java"]["ghl"]["mean_run2_minus_run1_reference_f1"] == pytest.approx(.01)

