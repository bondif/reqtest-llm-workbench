"""Prepare the small, preselected TestCase-Eval Task 1 cache for local use."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "cache" / "testcase-eval"
OUT = ROOT / "results" / "testcase-eval"
IDS = "1987B 1950C 1974A 1950A 1972A 1983B 2036C 1978A 2019A 1975B 2033D 2038A 2008E 1977C 1986F 2026C 1951C 2018B 1970C3 2048D 1981E 2004E 2030G1 2031E 2045B 1970G3 1970F3 2023E 2030G2 2003E1".split()
SEED = 20261012
LANGS = ("Python 3", "C++17 (GCC 7-32)", "C++20 (GCC 13-64)", "Java 21", "Java 8")


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    problems = {r["problem_id"]: r for r in pq.read_table(CACHE / "problem.parquet").to_pylist()}
    prompts = {r["extra_info"]["problem_id"]: r["prompt"][0]["content"]
               for r in pq.read_table(CACHE / "task1-direct-prompts.parquet").to_pylist()}
    all_rows = pq.read_table(CACHE / "submission_all.parquet").to_pylist()
    eligibility = {}
    for r in all_rows:
        if r["language"] in LANGS:
            cell = eligibility.setdefault(r["problem_id"], {"right_submission": 0, "wrong_submission": 0})
            if r["type"] in cell:
                cell[r["type"]] += 1
    eligible = sorted(
        (p for p in problems.values()
         if eligibility.get(p["problem_id"], {}).get("right_submission", 0) >= 2
         and eligibility.get(p["problem_id"], {}).get("wrong_submission", 0) >= 15),
        key=lambda p: (p["rating"], p["problem_id"]),
    )
    n = len(eligible)
    strata = (eligible[:n // 3], eligible[n // 3:2 * n // 3], eligible[2 * n // 3:])
    selector = random.Random(SEED)
    sampled = [p["problem_id"] for stratum in strata for p in selector.sample(stratum, 10)]
    if sampled != IDS:
        raise ValueError("Frozen problem IDs no longer match seeded, rating-stratified sample selection")
    rows = [r for r in all_rows if r["problem_id"] in set(IDS) and r["language"] in LANGS]
    rng = random.Random(SEED)
    tasks = []
    source_records = []
    for problem_id in IDS:
        p = problems[problem_id]
        correct = [r for r in rows if r["problem_id"] == problem_id and r["type"] == "right_submission"]
        wrong = [r for r in rows if r["problem_id"] == problem_id and r["type"] == "wrong_submission"]
        # Balance the sampled faulty references across the supported language families.
        chosen_wrong = []
        for language in LANGS:
            candidates = [r for r in wrong if r["language"] == language]
            rng.shuffle(candidates)
            chosen_wrong.extend(candidates[:6])
        rng.shuffle(correct)
        selected = correct[:3] + chosen_wrong
        for r in selected:
            source_records.append({
                "problem_id": problem_id, "submission_id": int(r["id"]),
                "language": r["language"], "kind": r["type"], "verdict": r["verdict"],
                "source": r["source"], "source_sha256": digest(r["source"]),
            })
        tasks.append({
            "problem_id": problem_id, "title": p["title"], "rating": int(p["rating"]),
            "statement": p["prompt"], "official_task1_prompt": prompts[problem_id],
            "problem_sha256": digest(p["prompt"]), "official_prompt_sha256": digest(prompts[problem_id]),
        })
    source_records.sort(key=lambda r: (r["problem_id"], r["kind"], r["language"], r["submission_id"]))
    (OUT / "local-inputs.json").write_text(json.dumps({"tasks": tasks, "submissions": source_records}, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "protocol": "evaluation/TESTCASE_EVAL_PROTOCOL.md", "sample_seed": SEED,
        "problem_ids": IDS, "n_problems": len(tasks), "n_submissions": len(source_records),
        "eligible_problem_count": n,
        "rating_strata": [{
            "n_eligible": len(group), "min_rating": int(group[0]["rating"]),
            "max_rating": int(group[-1]["rating"]), "selected": sum(p["problem_id"] in IDS for p in group),
        } for group in strata],
        "submissions_by_kind": {kind: sum(r["kind"] == kind for r in source_records) for kind in ("right_submission", "wrong_submission")},
        "selected_inputs_sha256": hashlib.sha256((OUT / "local-inputs.json").read_bytes()).hexdigest(),
        "upstream_revisions": {
            "problem": "b5cc0cc4589f5e38c1b010c24a4c5f513009278e",
            "submissions": "7de1bb5d7b3143418147a84d34594be162ef7821",
            "task1_prompts": "294e91a4b1cbc3a93428e663afc112a017e1d5c2",
        },
        "distribution": "Raw public data remains in ignored data/cache; do not redistribute without license clarification.",
    }
    (OUT / "sample-manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
