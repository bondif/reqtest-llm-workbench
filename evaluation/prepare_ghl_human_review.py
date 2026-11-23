"""Create a blinded human review packet from the frozen GHL comparison outputs."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

ARMS = ("traceable", "rag", "ghl")
LANGUAGES = ("java", "php")
RUBRIC = ("requirement_coverage_1_5", "test_correctness_1_5", "unsupported_claims_1_5", "actionability_1_5")
DATASET_SHA = "62fc92bbb1bdefd23eccfd39df4c001879a846f94f72fbfed099611492c5ec81"


def _load(path):
    rows = []
    with Path(path).open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def prepare(results: Path, out: Path, key_path: Path, n_per_language=40, sample_seed=20261011,
            order_seed=20261012):
    arm_rows = {}
    for language in LANGUAGES:
        for arm in ARMS:
            path = results / f"req2test-expanded-200-{language}" / f"{arm}.jsonl"
            arm_rows[(language, arm)] = {str(row["id"]): row for row in _load(path)}
        sets = [set(arm_rows[(language, arm)]) for arm in ARMS]
        if not sets[0] == sets[1] == sets[2] or len(sets[0]) != 200:
            raise ValueError(f"Expected identical, complete 200-case arms for {language}")
        for case_id in sets[0]:
            rows = [arm_rows[(language, arm)][case_id] for arm in ARMS]
            if len({row.get("requirement") for row in rows}) != 1:
                raise ValueError(f"Requirement mismatch for {language} {case_id}")

    selected = {}
    for language in LANGUAGES:
        ids = list(arm_rows[(language, "ghl")])
        ids.sort(key=lambda case_id: hashlib.sha256(
            f"{sample_seed}\0{language}\0{case_id}".encode("utf-8")).digest())
        selected[language] = ids[:n_per_language]

    entries = []
    for language in LANGUAGES:
        for case_id in selected[language]:
            for arm in ARMS:
                row = arm_rows[(language, arm)][case_id]
                try:
                    payload = json.loads(row.get("raw_output", ""))
                except json.JSONDecodeError:
                    payload = {"raw_output": row.get("raw_output", "")}
                display = {
                    "test_source": payload.get("generated_test_code", ""),
                    "structured_test_cases": payload.get("test_cases", []),
                    "assumptions": payload.get("assumptions", []),
                }
                entries.append({"condition": f"{language}:{arm}", "language": language,
                                "original_id": case_id, "requirement": row["requirement"],
                                "generated_output": json.dumps(display, ensure_ascii=False, indent=2)})
    random.Random(order_seed).shuffle(entries)
    out.parent.mkdir(parents=True, exist_ok=True)
    columns = ["item_id", "requirement", "generated_output", *RUBRIC, "reviewer_id", "comments"]
    with out.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for index, row in enumerate(entries, 1):
            writer.writerow({"item_id": f"GHL{index:04d}", "requirement": row["requirement"],
                             "generated_output": row["generated_output"]})
    key_path.parent.mkdir(parents=True, exist_ok=True)
    with key_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["item_id", "condition", "language", "original_id"])
        writer.writeheader()
        for index, row in enumerate(entries, 1):
            writer.writerow({"item_id": f"GHL{index:04d}", "condition": row["condition"],
                             "language": row["language"], "original_id": row["original_id"]})
    manifest = {"dataset_sha256": DATASET_SHA, "sample_seed": sample_seed, "presentation_order_seed": order_seed,
                "selected_requirements_per_language": n_per_language, "conditions": list(ARMS),
                "languages": list(LANGUAGES), "artifacts_per_reviewer": len(entries),
                "ratings_per_reviewer": len(entries), "reference_test_hidden": True,
                "private_key_path": str(key_path)}
    out.with_name("sample-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results"))
    parser.add_argument("--out", type=Path, default=Path("results/ghl-human-review/annotation-template.csv"))
    parser.add_argument("--key", type=Path, default=Path("results/ghl-human-review/private/unblinding-key.csv"))
    parser.add_argument("--n-per-language", type=int, default=40)
    parser.add_argument("--sample-seed", type=int, default=20261011)
    parser.add_argument("--order-seed", type=int, default=20261012)
    args = parser.parse_args()
    print(json.dumps(prepare(args.results, args.out, args.key, args.n_per_language,
                             args.sample_seed, args.order_seed), indent=2))


if __name__ == "__main__":
    main()
