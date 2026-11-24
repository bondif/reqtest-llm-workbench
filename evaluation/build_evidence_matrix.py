"""Rebuild the paper's evidence matrix from saved, model-free study outputs.

Run from any working directory:
    python evaluation/build_evidence_matrix.py
    python evaluation/build_evidence_matrix.py --check

The studies use different samples and estimands. This script keeps them separate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUTPUT = RESULTS / "evidence-matrix.json"


def source(path: str) -> dict:
    target = ROOT / path
    return {"path": path, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()}


def read(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def fraction(condition: dict) -> dict:
    n = condition["n_requirements"]
    passed = condition["valid_suite_count"]
    score = condition["requirement_equal_weighted_kill_rate"]
    return {
        "reference_gate_passes": passed,
        "requirements": n,
        "reference_gate_rate": passed / n,
        "effective_requirement_score": score,
        "mean_kill_fraction_among_reference_gate_passes": score / (passed / n) if passed else None,
        "mutants_killed": condition["raw_mutants_killed"],
        "mutants_listed": condition["raw_mutants_total"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the saved derived JSON")
    args = parser.parse_args()

    paths = ["results/apitestgenie-prompt-fastapi-40-three-run-summary.json"]
    repeat = read(paths[0])
    fastapi = {}
    for run in ("v4", "v5", "v6"):
        path = f"results/apitestgenie-prompt-fastapi-40-host-{run}/COMPARISON_REPORT.json"
        paths.append(path)
        report = read(path)
        paired = report["comparisons"]["reqtest_traceable"]
        fastapi[run] = {
            "reqtest_traceable": fraction(paired["condition"]),
            "adapted_prompt": fraction(paired["reference"]),
        }
        if run == "v4":
            gold = report["comparisons"]["restestbench_golden_reference"]
            fastapi["golden_tests"] = fraction(gold["condition"])
        listed = next(row for row in repeat["runs"] if row["run"] == run)
        assert listed["valid_suites"] == fastapi[run]["adapted_prompt"]["reference_gate_passes"]
        assert math.isclose(
            listed["requirement_equal_weighted_kill_rate"],
            fastapi[run]["adapted_prompt"]["effective_requirement_score"],
            abs_tol=1e-12,
        )
    baseline = fastapi["v4"]["reqtest_traceable"]
    assert all(fastapi[run]["reqtest_traceable"] == baseline for run in ("v5", "v6"))
    assert fastapi["golden_tests"]["reference_gate_passes"] == 39
    assert math.isclose(fastapi["golden_tests"]["effective_requirement_score"], 0.975)
    fastapi["exploratory_repeat_bootstrap"] = repeat["exploratory_hierarchical_paired_bootstrap"]

    restestbench = {}
    services = {
        "fastapi": "results/restestbench-fastapi-unscored-40-summary.json",
        "nestjs": "results/restestbench-nestjs-holdout-18-summary.json",
        "todoapp": "results/restestbench-todoapp-comparison-14-summary.json",
    }
    for service, path in services.items():
        paths.append(path)
        report = read(path)
        restestbench[service] = {
            "sample_design": report["study"],
            "arms": {
                name: {
                    "reference_gate_passes": arm["valid_passes"],
                    "requirements": arm["requirements"],
                    "mutants_killed": arm["mutants_killed"],
                    "mutants_listed": arm["mutants_listed"],
                }
                for name, arm in report["arms"].items()
            },
            "contract_minus_traceable_ci": report["paired"]["bootstrap_95_percentile_interval"],
        }

    analysis_path = "results/raitg-four-service-120b/analysis.json"
    csv_path = "results/raitg-four-service-120b/per-requirement-metrics.csv"
    paths.extend((analysis_path, csv_path))
    analysis = read(analysis_path)
    groups: dict[tuple[str, str], list[tuple[int, float]]] = {}
    with (ROOT / csv_path).open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            key = row["arm"], row["service"]
            groups.setdefault(key, []).append(
                (int(row["valid_on_original"]), float(row["requirement_mutant_score"]))
            )
    raitg = {}
    for arm_name, summary in analysis["arm_summaries"].items():
        services_for_arm = []
        for service in analysis["service_sample_sizes"]:
            records = groups[arm_name, service]
            saved = summary[service]
            assert len(records) == saved["requirements"]
            assert sum(valid for valid, _ in records) == saved["valid"]
            assert math.isclose(
                sum(score for _, score in records) / len(records),
                saved["mean_requirement_mutant_score"],
                abs_tol=1e-12,
            )
            services_for_arm.append(saved)
        equal_valid = sum(item["valid_rate"] for item in services_for_arm) / len(services_for_arm)
        equal_score = sum(item["mean_requirement_mutant_score"] for item in services_for_arm) / len(services_for_arm)
        assert math.isclose(equal_valid, summary["equal_service_valid_rate"], abs_tol=1e-12)
        assert math.isclose(equal_score, summary["equal_service_requirement_mutant_score"], abs_tol=1e-12)
        raitg[arm_name] = {
            "requirements": sum(item["requirements"] for item in services_for_arm),
            "equal_service_reference_gate_rate": equal_valid,
            "equal_service_requirement_mutant_score": equal_score,
        }

    skip_path = (
        "results/restestbench-fastapi-unscored-40/reqtest_contract20/fastapi/"
        "generated_tests/req_11/test_api.py"
    )
    paths.append(skip_path)
    skipped_source = (ROOT / skip_path).read_text(encoding="utf-8")
    req11 = next(row for row in read(services["fastapi"])["per_requirement"]
                 if row["requirement_id"] == 11)
    assert "@pytest.mark.skip(" in skipped_source
    assert req11["contract"]["valid_pass"] and req11["contract"]["mutants_killed"] == 0
    assert req11["traceable"]["valid_pass"] and req11["traceable"]["mutants_killed"] == 2
    restestbench["fastapi"]["contract_skip_adjusted_reference_passes"] = (
        restestbench["fastapi"]["arms"]["reqtest_contract20"]["reference_gate_passes"] - 1
    )

    req16 = next(row for row in read(services["fastapi"])["per_requirement"]
                 if row["requirement_id"] == 16)
    assert req16["traceable"]["valid_pass"] and req16["traceable"]["mutants_killed"] == 1
    assert req16["golden_tests"]["valid_pass"] and req16["golden_tests"]["mutants_killed"] == 2
    req16_source = (
        "results/restestbench-fastapi-unscored-40/reqtest_traceable20/fastapi/"
        "generated_tests/req_16/test_api.py"
    )
    paths.append(req16_source)
    assert "response.status_code == 404" in (ROOT / req16_source).read_text(encoding="utf-8")

    req8_audit = (
        "results/apitestgenie-prompt-fastapi-40-host-v4/fastapi/"
        "generated_tests/req_8/test.prompt-audit.json"
    )
    paths.append(req8_audit)
    assert not read(req8_audit)["code_extracted"]
    assert [8 in next(item for item in repeat["runs"] if item["run"] == run)
            ["valid_suite_fail_requirement_ids"] for run in ("v4", "v5", "v6")] == [True, False, True]

    result = {
        "schema_version": 1,
        "scope": "Descriptive synthesis of distinct saved studies; no cross-study pooled effect",
        "fastapi_repeated_prompt": fastapi,
        "restestbench_service_studies": restestbench,
        "raitg_four_service": raitg,
        "failure_examples": {
            "fastapi_requirement_11": {
                "finding": "The contract suite is skipped by pytest, yet the benchmark reference gate records pass; it kills zero of two mutants.",
                "source": skip_path,
            },
            "adapted_prompt_requirement_8": {
                "finding": "Runs v4 and v6 yielded no extracted test code; v5 passed the reference gate.",
                "source": req8_audit,
            },
            "fastapi_requirement_16": {
                "finding": "The traceable test passes the reference service and kills one of two listed mutants; the golden test kills both. The second mutant changes error detail while retaining status 404.",
                "source": req16_source,
            },
        },
        "input_files": [source(path) for path in paths],
    }
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        assert OUTPUT.read_text(encoding="utf-8") == rendered, "Saved evidence matrix differs from source artifacts"
        print(f"Verified {OUTPUT.relative_to(ROOT)} against {len(paths)} input files")
    else:
        OUTPUT.write_text(rendered, encoding="utf-8")
        print(f"Wrote {OUTPUT.relative_to(ROOT)} from {len(paths)} input files")


if __name__ == "__main__":
    main()
