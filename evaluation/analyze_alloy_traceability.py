"""Offline audit of per-test evidence links against their source requirements."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def norm(text: str) -> str:
    return " ".join(text.casefold().split())


def audit(path: Path) -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf8").splitlines() if line.strip()]
    statuses = Counter(row.get("status", "missing") for row in rows)
    req_id_correct = evidence_nonempty = evidence_verbatim = evidence_unique = 0
    all_instances = successful_rows = strict_traceable_rows = 0
    per_requirement = []
    for row in rows:
        if row.get("status") != "complete":
            continue
        successful_rows += 1
        cases = row.get("instances", [])
        requirement = norm(row.get("requirement", ""))
        row_hits = 0
        quotes = set()
        row_has_complete_verbatim_evidence = bool(cases)
        for case in cases:
            all_instances += 1
            req_id_correct += row.get("requirement_id") == row.get("model_id", "") + "/" + row.get("requirement_id", "").split("/", 1)[-1]
            evidence = norm(case.get("evidence", ""))
            if evidence:
                evidence_nonempty += 1
                quotes.add(evidence)
                if evidence in requirement:
                    evidence_verbatim += 1
                    row_hits += 1
                else:
                    row_has_complete_verbatim_evidence = False
            else:
                row_has_complete_verbatim_evidence = False
        evidence_unique += len(quotes)
        strict_traceable_rows += row_has_complete_verbatim_evidence
        per_requirement.append({"requirement_id": row.get("requirement_id"), "n_instances": len(cases),
                                "verbatim_evidence_instances": row_hits,
                                "verbatim_evidence_fraction": row_hits / len(cases) if cases else 0.0})
    return {"file": str(path), "requirements": len(rows), "status_counts": dict(statuses),
            "historically_schema_valid_requirements": successful_rows, "returned_instances": all_instances,
            "requirements_passing_current_strict_evidence_check": strict_traceable_rows,
            "requirement_ids_consistent": req_id_correct,
            "nonempty_evidence": evidence_nonempty,
            "evidence_verbatim_substring": evidence_verbatim,
            "distinct_normalized_quotes": evidence_unique,
            "verbatim_evidence_precision": evidence_verbatim / evidence_nonempty if evidence_nonempty else None,
            "verbatim_evidence_per_returned_instance": evidence_verbatim / all_instances if all_instances else 0.0,
            "per_requirement": per_requirement,
            "interpretation": "Lexical provenance check only; substring overlap does not establish that the generated scenario actually tests the quoted behavior."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("outputs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "results/alloy-formal-evaluation/traceability-audit.json")
    args = parser.parse_args()
    result = {path.stem: audit(path) for path in args.outputs}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps({name: {k: v for k, v in value.items() if k != "per_requirement"}
                      for name, value in result.items()}, indent=2))


if __name__ == "__main__":
    main()
