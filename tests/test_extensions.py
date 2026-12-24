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


def test_candidate_analysis_rebuild(tmp_path):
    folder = ROOT / "results/candidate-analysis"
    subprocess.run([sys.executable, str(ROOT/"evaluation/prospective/candidate_limits.py"),
                    "--out", str(tmp_path)], check=True, cwd=ROOT)
    for name in ("summary.json", "pairs.csv"):
        assert (tmp_path/name).read_bytes() == (folder/name).read_bytes()
    data = json.loads((tmp_path/"summary.json").read_text())
    for study, n, hits in (("original", 33, 139), ("business", 155, 25)):
        arms = data[study]["pooled"]
        assert arms["published_prompt"]["candidates"] == 0
        assert arms["basic"]["candidates"] == n and arms["basic"]["matched"] == hits
        for arm in arms.values():
            curve = list(arm["expected"].values())
            assert sorted(curve) == curve and curve[0] == arm["strict"] and curve[-1] == arm["matched"]
    assert all(len(arm["distinct"]) == 16 for arm in data["original"]["pooled"].values())
    assert data["audit"]["probe"] == {"survived": 3}
    assert data["audit"]["business"]["screen"] == {"direct": 14, "indirect": 2}
    assert data["audit"]["original"]["screen"] == {"direct": 27, "indirect": 1, "ambiguous": 3}


def test_uniform_selection_boundaries(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "evaluation/prospective"))
    from candidate_limits import credit
    assert credit(0, 0, 4) == credit(3, 0, 1) == credit(3, 1, 0) == 0
    assert credit(3, 2, 2) == credit(3, 1, 4) == 1
    assert 6 * credit(4, 2, 2) == 5


def test_inspection_rules_and_isolation_units():
    data = json.loads((ROOT/"results/candidate-analysis/summary.json").read_text())
    basic = data["business"]["pooled"]["basic"]
    for key, expected in (("expected", [15.68, 18.04, 19.77, 25]),
                          ("isolated", [14.91, 17.05, 18.64, 24]),
                          ("isolated_direct", [13.81, 15.55, 16.84, 22]),
                          ("inspected", [43, 64, 84, 155])):
        assert [round(basic[key][str(k)], 2) for k in (2, 3, 4, 16)] == expected
    for study in ("original", "business"):
        for arm in data[study]["pooled"].values():
            for k, total in arm["expected"].items():
                assert arm["strict"] <= arm["isolated_direct"][k] <= arm["isolated"][k] <= total
            assert max(arm["inspected"].values()) == arm["candidates"]
    blocks = [data["audit"][study] for study in ("original", "business")]
    assert sum(r["same_line_pairs"] for r in blocks) == 42
    assert sum(sum(r["test_mutant_outcomes"].values()) for r in blocks) == 60
    assert sum(r["test_mutant_outcomes"]["reproduced"] for r in blocks) == 52


def test_first_lead_by_service_and_omission():
    data = json.loads((ROOT/"results/candidate-analysis/summary.json").read_text())
    thresholds = data["business"]["threshold_sensitivity"]
    for criterion, pooled, library, counts in (
        ("expected", 3, 4, {"2": 8, "3": 24}),
        ("isolated", 3, 6, {"2": 2, "3": 29, "4": 1}),
        ("isolated_direct", 4, None, {"3": 8, "4": 22, "5": 2}),
    ):
        row = thresholds[criterion]
        assert row["pooled"]["first_lead"] == pooled
        assert row["services"]["warehouse"]["first_lead"] == 0
        assert row["services"]["library"]["first_lead"] == library
        assert row["omission_counts"] == counts and len(row["omit_one"]) == 32
        for k, gap in enumerate(row["pooled"]["gap_by_limit"]):
            total = data["business"]["pooled"]["basic"][criterion][str(k)]
            assert abs(32*gap - (16 - total)) < 1e-10
    assert thresholds["isolated_direct"]["services"]["library"]["exhaustive_gap"] == "0"
    assert thresholds["isolated"]["omit_one"]["L11"] == 4


def test_equal_service_weights_after_omission(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "evaluation/prospective"))
    from candidate_limits import threshold_sensitivity
    # After omitting a2, a1 wins and b1, b2 lose. Equal service weights give a tie.
    rows = [dict(service=c[0], case_id=c, strategy=arm, strict=True, n=0, listed=1,
                 kills=int((c[0] == "a") == (arm == "basic")))
            for c in ("a1", "a2", "b1", "b2") for arm in ("basic", "published_prompt")]
    result = threshold_sensitivity(rows)["expected"]
    assert result["omission_counts"] == {"none": 4}
    assert result["services"]["a"]["first_lead"] == 0


def test_mixture_and_repeated_sources():
    data = json.loads((ROOT/"results/candidate-analysis/summary.json").read_text())
    assert data["mixture"]["strict"] == {"intercept": 11, "slope": -19, "tie_weight": "11/19"}
    assert data["mixture"]["matched"] == {"intercept": 7, "slope": -29, "tie_weight": "7/29"}
    assert data["repeats"] == {"distinct_sources": {"1": 12, "2": 30, "3": 86}, "varying_scores": 34}
