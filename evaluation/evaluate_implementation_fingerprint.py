"""Demonstrate that changing packaged prompt/code source invalidates a resume."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from reqtest import __version__
from reqtest.cli import _RESUME_FIELDS, _implementation_sha256, _validate_resume_metadata


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        package = Path(temporary) / "reqtest"
        prompt_module = package / "prompts" / "traceable.py"
        prompt_module.parent.mkdir(parents=True)
        prompt_module.write_text("SYSTEM_PROMPT = 'prompt revision A'\n", encoding="utf-8")
        first = _implementation_sha256(package)
        prompt_module.write_text("SYSTEM_PROMPT = 'prompt revision B'\n", encoding="utf-8")
        second = _implementation_sha256(package)
    assert first != second
    assert "implementation_sha256" in _RESUME_FIELDS

    resume = {key: "same" for key in _RESUME_FIELDS}
    saved = resume | {"implementation_sha256": first}
    current = resume | {"implementation_sha256": second}
    try:
        _validate_resume_metadata(saved, current)
    except ValueError as exc:
        outcome = str(exc)
        assert "implementation_sha256" in outcome
    else:
        raise AssertionError("resume accepted a changed package source fingerprint")

    result = {
        "prompt_source_revision_a_sha256": first,
        "prompt_source_revision_b_sha256": second,
        "fingerprints_differ": first != second,
        "implementation_sha256_is_required_resume_field": True,
        "changed_source_resume_outcome": f"rejected: {outcome}",
        "current_package_implementation_sha256": _implementation_sha256(),
        "reqtest_version": __version__,
        "llm_inference": False,
        "scope": "helper-level resume identity check using a synthetic package source file",
    }
    output = Path(__file__).resolve().parents[1] / "results/implementation-fingerprint-evaluation/analysis.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
