#!/usr/bin/env python3
"""Check published FullTeaching RQ1 summary arithmetic and raw-output references.

This audit verifies document arithmetic and artifact correspondence. It does
not independently judge whether a scenario covers a requirement.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import re
import statistics
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/cache/fullteaching-system-test-audit"
OUT = ROOT / "results/literature/fullteaching-coverage-summary-audit-2026-10-12.json"
DETAILS = {
    "gpt-4o-few-shot": "docs/RQ1-TestScenarios-GPT4o-FShot.md",
    "gpt-4o-few-shot-cot": "docs/RQ1-TestScenarios-GPT4o-CoT.md",
    "gpt-4o-mini-few-shot": "docs/RQ1-TestScenarios-GPT4o-mini-FShot.md",
    "gpt-4o-mini-few-shot-cot": "docs/RQ1-TestScenarios-GPT4o-mini-CoT.md",
}
ARCHIVES = {
    "gpt-4o": "zenodo/GPT-4oRQ1-2ExecutionData.zip",
    "gpt-4o-mini": "zenodo/GPT-4ominiRQ1-2ExecutionData.zip",
}
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
FILENAME = re.compile(r"`(RQ1-[^`]+\.txt)`")
REQUIREMENT_ROW = re.compile(r"^\|\s*\d+(?:\.\d+)?\s*\|", re.MULTILINE)


def cells(line: str) -> list[str]:
    return [part.strip() for part in line.strip().strip("|").split("|")]


def number(value: str) -> float:
    match = NUMBER.search(value.replace(",", "."))
    if not match:
        raise ValueError(f"No numeric value in {value!r}")
    return float(match.group())


def load_archive_members() -> dict[str, set[str]]:
    result = {}
    for model, rel in ARCHIVES.items():
        with zipfile.ZipFile(CACHE / rel) as archive:
            result[model] = {Path(name).name for name in archive.namelist() if name.startswith("RQ1-")}
    return result


def parse_details(denominator: int) -> dict[str, dict]:
    manifests = load_archive_members()
    result = {}
    for condition, rel in DETAILS.items():
        text = (CACHE / rel).read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith("|") and "GPT 4o" in line)
        parsed = cells(row)
        values = [number(value) for value in parsed[2:7]]
        counts = [round(value * denominator / 100) for value in values]
        exact_values = [count * 100 / denominator for count in counts]
        avg, median, sd = map(number, parsed[7:10])
        model = "gpt-4o-mini" if "mini" in condition else "gpt-4o"
        referenced = FILENAME.findall(text)
        matched = sorted(set(referenced) & manifests[model])
        result[condition] = {
            "source_path": rel,
            "execution_values_percent": values,
            "inferred_covered_requirement_counts": counts,
            "inferred_requirement_denominator": denominator,
            "reported_average_percent": avg,
            "reported_median_percent": median,
            "reported_sd_percent": sd,
            "recomputed_average_percent": statistics.mean(values),
            "recomputed_median_percent": statistics.median(values),
            "recomputed_sample_sd_percent": statistics.stdev(values),
            "recomputed_population_sd_percent": statistics.pstdev(values),
            "referenced_execution_outputs": len(referenced),
            "matched_archived_output_names": len(matched),
            "unmatched_references": sorted(set(referenced) - manifests[model]),
            "unreferenced_archived_outputs": sorted(manifests[model] - set(referenced)),
            "detail_statistics_match_to_2dp": (
                round(avg, 2) == round(statistics.mean(exact_values), 2)
                and round(median, 2) == round(statistics.median(exact_values), 2)
                and int(sd * 100) == int(statistics.stdev(exact_values) * 100)
            ),
            "recomputed_average_percent": statistics.mean(exact_values),
            "recomputed_median_percent": statistics.median(exact_values),
            "recomputed_sample_sd_percent": statistics.stdev(exact_values),
        }
    return result


def parse_consolidated_summary(details: dict[str, dict]) -> dict[str, dict]:
    text = (CACHE / "docs/Results-Summary.md").read_text(encoding="utf-8").split(
        "# Research Question 2", 1
    )[0]
    rows = [cells(line) for line in text.splitlines()
            if line.startswith("|") and "gpt-4o" in line.lower()]
    mapping = {
        ("gpt-4o", "few shot"): "gpt-4o-few-shot",
        ("gpt-4o", "few shot + cot"): "gpt-4o-few-shot-cot",
        ("gpt-4o-mini", "few shot"): "gpt-4o-mini-few-shot",
        ("gpt-4o-mini", "few shot + cot"): "gpt-4o-mini-few-shot-cot",
    }
    output = {}
    for row in rows:
        model_text, prompt_text = row[0].lower(), row[1].lower().replace("-", " ")
        model = "gpt-4o-mini" if "mini" in model_text else "gpt-4o"
        prompt = "few shot + cot" if "cot" in prompt_text else "few shot"
        key = mapping[(model, prompt)]
        summary_values = {"average": number(row[2]), "median": number(row[3]), "sd": number(row[4])}
        audited = details[key]
        recomputed = {
            "average": audited["recomputed_average_percent"],
            "median": audited["recomputed_median_percent"],
            "sd": audited["recomputed_sample_sd_percent"],
        }
        output[key] = {
            "summary_source_values": summary_values,
            "recomputed_from_five_executions": recomputed,
            "matching_fields_to_2dp": [name for name in summary_values
                                        if (int(summary_values[name] * 100) == int(recomputed[name] * 100)
                                            if name == "sd" else
                                            round(summary_values[name], 2) == round(recomputed[name], 2))],
            "mismatched_fields_to_2dp": [name for name in summary_values
                                         if (int(summary_values[name] * 100) != int(recomputed[name] * 100)
                                             if name == "sd" else
                                             round(summary_values[name], 2) != round(recomputed[name], 2))],
        }
    return output


def main() -> None:
    baseline = (CACHE / "docs/RQ1-TestScenarios-Baseline.md").read_text(encoding="utf-8")
    denominator = len(REQUIREMENT_ROW.findall(baseline.split("## Coverage Matrix", 1)[1]))
    details = parse_details(denominator)
    consolidated = parse_consolidated_summary(details)
    output = {
        "audited_utc": datetime.now(timezone.utc).isoformat(),
        "repository": "https://github.com/giis-uniovi/retorch-llm-rp",
        "commit": "d8cdb73769d6e45f8290d6f72078e3d90d8e01ff",
        "scope": "Recalculate published five-run descriptive statistics and reconcile each named execution output with the public Zenodo archive.",
        "detailed_conditions": details,
        "consolidated_summary_comparison": consolidated,
        "limitations": [
            "This recalculates aggregate arithmetic from coverage values already reported by the authors; it does not independently rescore semantic requirement coverage.",
            "The outputs and study concern FullTeaching web-system scenarios, not ReqTest's REST API mutation benchmark, so these measures are not a matched quality comparison.",
            "Agreement between report filenames and archived outputs establishes artifact correspondence, not the protocol used to launch the repeated RQ1 runs.",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(OUT),
        "conditions": {key: {
            "reported_values": item["summary_source_values"],
            "recomputed": item["recomputed_from_five_executions"],
            "mismatches": item["mismatched_fields_to_2dp"],
        } for key, item in consolidated.items()},
        "all_detail_stats_match": all(x["detail_statistics_match_to_2dp"] for x in details.values()),
        "all_archived_files_reconciled": all(
            x["matched_archived_output_names"] == 5 and not x["unmatched_references"]
            for x in details.values()
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
