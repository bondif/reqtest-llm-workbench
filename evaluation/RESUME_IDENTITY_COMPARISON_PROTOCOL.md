# Checkpoint identity comparison protocol

Frozen 2026-10-12 before running the comparison. No paid inference is permitted or needed; use RAITG's deterministic stub backend and ReqTest's local checkpoint validation helper only. Purpose: test whether the inspected RAITG run-log resume will accept a result produced for the same requirement ID when the requirement text changes, and whether the ReqTest checker rejects stale case content.

## Procedure

1. Import RAITG's `scripts/run_experiment.py` from pinned commit `aede3cdff9f1050b428610fa3f4ee82c4870c709`; monkeypatch its dataset loader to return one frozen public requirement and then a version with only `statement` changed. Run its actual `main()` twice with `--conditions unverified --backend stub`, the same temporary output directory, and its default resume behavior. Replace only mutation scoring with a fixed zero-cost deterministic function so the test isolates checkpoint identity. Count calls to generation and compare the saved artifact's `req.statement` with the second input.
2. Construct a ReqTest JSONL checkpoint row for the original requirement and validate it against the changed requirement using `reqtest.cli._read_checkpoint_outputs`; record whether it rejects the stale content.
3. Report only this one-case software-behavior observation. It is not an end-to-end provider comparison, a field-wide feature census, nor evidence of test quality. Record source revisions, hashes, and exact output. Do not alter upstream source or existing evaluation data.

## Expected interpretation

If RAITG reuses the old row without generation and ReqTest rejects its mismatched case content, this establishes a checkpoint-identity difference for these inspected versions. It does not show users encounter stale checkpoints, nor that ReqTest is unique among tools or superior overall. The RAITG test uses a stub and ReqTest's helper rather than matching complete user workflows.
