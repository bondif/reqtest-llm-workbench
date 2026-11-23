from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAITG_ROOT = ROOT / "data" / "cache" / "TestCaseGen_Research"
RAITG_SCRIPTS = RAITG_ROOT / "scripts"
RESULTS = ROOT / "results" / "resume-identity-comparison"
PINNED_COMMIT = "aede3cdff9f1050b428610fa3f4ee82c4870c709"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if not (RAITG_ROOT / ".git").exists():
        raise SystemExit(f"Missing cached RAITG repository: {RAITG_ROOT}")
    actual_commit = subprocess.check_output(
        ["git", "-C", str(RAITG_ROOT), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual_commit != PINNED_COMMIT:
        raise SystemExit(f"RAITG revision mismatch: {actual_commit}")

    # Load the exact upstream runner from the pinned checkout. Its own stub
    # backend exercises the real CLI orchestration without provider calls.
    sys.path.insert(0, str(RAITG_SCRIPTS))
    spec = importlib.util.spec_from_file_location(
        "pinned_raitg_run_experiment", RAITG_SCRIPTS / "run_experiment.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the pinned RAITG runner")
    raitg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(raitg)

    public_req = json.loads((RAITG_ROOT / "datasets" / "combined.json").read_text(encoding="utf-8"))[0]
    original = copy.deepcopy(public_req)
    changed = copy.deepcopy(public_req)
    changed["statement"] += " (changed after the checkpoint was created)"

    generations = 0
    real_generate = raitg.generate_suite

    def count_generate(*args, **kwargs):
        nonlocal generations
        generations += 1
        return real_generate(*args, **kwargs)

    raitg.generate_suite = count_generate
    raitg.per_req_mutation_score = lambda doc, req, cache: 0.0

    with tempfile.TemporaryDirectory(prefix="reqtest-resume-identity-") as temp_dir:
        out_dir = Path(temp_dir) / "raitg-output"
        captured = io.StringIO()
        prior_argv = sys.argv[:]
        try:
            for version in (original, changed):
                raitg.load_dataset = lambda pilot=None, row=version: [copy.deepcopy(row)]
                sys.argv = [
                    "run_experiment.py", "--pilot", "1", "--conditions", "unverified",
                    "--backend", "stub", "--out", str(out_dir),
                ]
                with contextlib.redirect_stdout(captured):
                    status = raitg.main()
                if status != 0:
                    raise RuntimeError(f"Pinned RAITG runner returned {status}")
        finally:
            sys.argv = prior_argv

        artifact = json.loads(
            (out_dir / "runs" / f"unverified_{original['id']}.json").read_text(encoding="utf-8")
        )
        raitg_observation = {
            "generation_calls_across_two_runs": generations,
            "expected_calls_if_second_run_regenerated": 2,
            "second_run_reused_checkpoint": generations == 1,
            "saved_statement_matches_second_input": artifact["req"]["statement"] == changed["statement"],
            "saved_statement_matches_first_input": artifact["req"]["statement"] == original["statement"],
            "runner_output_mentions_resume": "resumed 1 already-completed requirements" in captured.getvalue(),
        }

    # Exercise ReqTest's real benchmark checkpoint content validator against
    # an output row belonging to the original version of the same case.
    from reqtest.cli import _read_checkpoint_outputs

    checkpoint_case = {
        "id": original["id"],
        "requirement": original["statement"],
        "reference_test": "assert response.status_code == 200",
        "language": "java",
        "strategy": "traceable",
    }
    reqtest_expected = dict(checkpoint_case, requirement=changed["statement"])
    with tempfile.TemporaryDirectory(prefix="reqtest-checkpoint-validator-") as temp_dir:
        raw = Path(temp_dir) / "traceable.jsonl"
        raw.write_text(json.dumps(checkpoint_case) + "\n", encoding="utf-8")
        try:
            _read_checkpoint_outputs(raw, [reqtest_expected], "java", "traceable")
        except ValueError as exc:
            reqtest_observation = {"rejects_stale_case_content": True, "error": str(exc)}
        else:
            reqtest_observation = {"rejects_stale_case_content": False, "error": None}

    report = {
        "protocol": "evaluation/RESUME_IDENTITY_COMPARISON_PROTOCOL.md",
        "inference_used": False,
        "provider_calls": 0,
        "raitg": raitg_observation,
        "reqtest": reqtest_observation,
        "interpretation": (
            "This one-case stub experiment demonstrates a stale-content reuse difference "
            "for the pinned implementations only; it does not demonstrate uniqueness, "
            "user impact, test quality, or field-wide superiority."
        ),
        "sources": {
            "raitg_commit": actual_commit,
            "raitg_runner_sha256": sha256(RAITG_SCRIPTS / "run_experiment.py"),
            "reqtest_cli_sha256": sha256(ROOT / "reqtest" / "cli.py"),
            "public_requirement_id": original["id"],
        },
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if (
        raitg_observation["second_run_reused_checkpoint"]
        and raitg_observation["saved_statement_matches_first_input"]
        and not raitg_observation["saved_statement_matches_second_input"]
        and reqtest_observation["rejects_stale_case_content"]
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
