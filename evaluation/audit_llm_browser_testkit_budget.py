#!/usr/bin/env python3
"""Verify the pinned llm-browser-testkit budget-control source audit.

The source snapshots live in results/llm-browser-testkit-prior-art and are
compared byte-for-byte with hashes recorded in this script. No inference or
network access is required.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "results" / "llm-browser-testkit-prior-art"
EXPECTED = {
    "src_budgets.rs": "840f6acc8ca39a79f623e15fb9158f3da76d23452edf198a829c02a4d69603e4",
    "src_runner.rs": "7d84fcaf1c68dcf9c5fe5f30923f0e3ec84b51412b7f06c52c1a84613e033bc8",
    "README.md": "09f6bebdf1d97a77a47a86b2cddddf6c7d496a33d5b3f86f127f8f9633d9c4d2",
}


def main() -> None:
    files = {name: (SNAPSHOT / name).read_bytes() for name in EXPECTED}
    hashes = {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}
    if hashes != EXPECTED:
        raise SystemExit(f"Pinned source hash mismatch: {hashes}")

    budgets = files["src_budgets.rs"].decode()
    runner = files["src_runner.rs"].decode()
    readme = files["README.md"].decode()
    facts = {
        "declares_preflight_llm_check": "fn check_pre_flight_llm(" in budgets,
        "declares_preflight_flat_check": "fn check_pre_flight_flat(" in budgets,
        "both_preflight_checks_marked_dead_code": budgets.count("#[allow(dead_code)]") >= 2,
        "runner_invokes_preflight_check": "check_pre_flight" in runner,
        "documents_global_per_test_budget": "per-test" in readme.lower() and "global" in readme.lower() and "budget" in readme.lower(),
        "documents_cost_tracking": "cost" in readme.lower() and "budget" in readme.lower(),
    }
    expected = {key: False for key in facts}
    expected.update(
        declares_preflight_llm_check=True,
        declares_preflight_flat_check=True,
        both_preflight_checks_marked_dead_code=True,
        documents_global_per_test_budget=True,
        documents_cost_tracking=True,
    )
    if facts != expected:
        raise SystemExit(f"Unexpected pinned-source findings: {facts}")
    result = {
        "repository": "https://github.com/floffel/llm-browser-testkit",
        "commit": "94e7f1fb39633b2621347a57a030171f8786abfb",
        "sha256": hashes,
        "findings": facts,
        "interpretation": "The README documents budget controls. The pinned source declares dead-code preflight helpers, and the inspected runner has no call site. This is a bounded source comparison, not a claim of global priority or test-quality superiority.",
    }
    out = SNAPSHOT / "audit.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
