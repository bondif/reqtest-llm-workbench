"""Offline checks of published joins and controlled contrasts."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/"results/extensions"


def test_rebuild_extension_data(tmp_path):
    dest = tmp_path/"reconstructed.json"
    subprocess.run([sys.executable, str(ROOT/"evaluation/prospective/extension_analysis.py"),
                    "--out", str(dest)], check=True, cwd=ROOT)
    assert json.loads(dest.read_text()) == json.loads((STUDY/"analysis.json").read_text())


def test_paired_scoring_units():
    data = json.loads((STUDY/"analysis.json").read_text())
    for label, n in (("original", 384), ("business", 64)):
        rows = data[label]["rows"]
        assert len(rows) == n
        assert all(r["matched"] <= r["listed"] and r["kills"] <= r["listed"] for r in rows)
        assert all(r["strict"] or r["kills"] == 0 for r in rows)
        assert all(r["matched"] <= r["hits_without_trace"] for r in rows)
    size = data["original"]["size"]
    assert size["multiple"]["matched"]-size["multiple"]["kills"] == 31
    assert size["one"]["changed"] == 0
    assert data["probe"]["statuses"] == {"reference_pass": 28, "assertion_failure": 11}


def test_fixture_manipulation_is_orthogonal():
    schedule = json.loads((STUDY/"factorial/plan.json").read_text())["schedule"]
    groups = {}
    for item in schedule:
        key = (item["case_id"], item["wording"], item["model"], item["repeat"])
        groups.setdefault(key, {})[item["fixture"]] = item["prompt"]
    assert len(groups) == 48
    for (case, *_), prompts in groups.items():
        key = "foo" if case == "F4" else "bar"
        line = f"\nFixture: use existing item identifier '{key}'."
        assert line in prompts[1] and prompts[1].replace(line, "") == prompts[0]
        assert key not in prompts[0].lower()


def test_calibrated_stateful_and_raitg_inputs():
    rows = json.loads((STUDY/"business/calibration.json").read_text())["rows"]
    assert len(rows) == 32
    assert all(r["reference"]["strict_pass"] and r["mutants"][0]["assertion_failure"] for r in rows)
    audit = json.loads((STUDY/"raitg.json").read_text())
    assert len(audit["fresh"]) == 688 and all(r["hash_matches_log"] for r in audit["fresh"])
    assert len(audit["published"]["pairs"]) == 80
    assert audit["summary"]["full"]["changed_attribution"] == 26

def test_joint_reversal_frequencies_and_isolated_replay(tmp_path):
    target = tmp_path/"summary.json"
    subprocess.run([sys.executable, str(ROOT/"evaluation/prospective/scoring_sensitivity.py"),
                    "--out", str(target)], check=True, cwd=ROOT)
    data = json.loads(target.read_text())
    assert data == json.loads((ROOT/"results/scoring-sensitivity/summary.json").read_text())
    for study, reversals, retained, extra, isolated in (
            ("original", 5254, 473, 31, 28), ("business", 9571, 25, 16, 15)):
        result = data[study]
        assert sum(result["signs"].values()) == result["draws"] == 10000
        assert result["signs"]["1,-1"] == result["reversals"] == reversals
        assert (result["retained"], result["extra"], result["isolated_detections"]) == (retained, extra, isolated)
        assert all(c["gap_counts"][1] < c["gap_counts"][0] for c in result["services"].values())
    assert data["original"]["services"]["flaskrestx_todos"]["gap_counts"][1] == 0
    assert {i for i, (x, y) in data["original"]["omitted_gap_points"].items() if x < 0 and y < 0} == {"F4", "T2"}
    assert data["message_probe"] == {"precise": {"total":22, "detected":5}, "vague": {"total":17, "detected":6}}
