"""Validation-gated portfolio selection for saved RESTestBench test runs.

Selection uses only executions against the unmutated implementation. It does
not inspect mutant results, scores, golden tests, or model outputs.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
from typing import Any

from .diagnostics import source_evidence, execution_evidence


class FallbackSelectionError(ValueError):
    """Raised when candidate runs are incomplete or cannot be safely paired."""


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FallbackSelectionError(f"Cannot read valid JSON from {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise FallbackSelectionError(f"Expected a JSON object in {path}")
    return value


def _sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _config(run_dir: Path, service: str, name: str) -> tuple[dict[str, Any], Path]:
    path = run_dir / service / "config.json"
    config = _read_json(path)
    configured_service = config.get("service", config.get("services"))
    if configured_service not in (service, [service], (service,)):
        raise FallbackSelectionError(f"{name} run config does not identify service {service!r}")
    phases = config.get("phases")
    if not isinstance(phases, list) or not {"generate", "execute", "evaluate"}.issubset(set(phases)):
        raise FallbackSelectionError(f"{name} run must contain generate, execute, and evaluate phases")
    requirements = config.get("requirements")
    if not isinstance(requirements, list) or not requirements:
        raise FallbackSelectionError(f"{name} run config has no frozen requirement ID list")
    return config, path


def _arm(run_dir: Path, service: str, name: str) -> dict[str, dict[str, Any]]:
    service_dir = run_dir / service
    manifest_path = service_dir / "generation_manifest.json"
    executions_path = service_dir / "execution_results.json"
    manifest = _read_json(manifest_path)
    executions = _read_json(executions_path)
    tests = manifest.get("tests")
    results = executions.get("results")
    if not isinstance(tests, list) or not isinstance(results, list):
        raise FallbackSelectionError(f"{name} arm is missing test or execution rows: {service_dir}")

    candidate_rows: dict[str, dict[str, Any]] = {}
    for row in tests:
        if not isinstance(row, dict) or row.get("service_name") != service:
            raise FallbackSelectionError(f"Unexpected test row in {name} manifest")
        if row.get("mode") != "valid" or row.get("mutant_index") is not None:
            raise FallbackSelectionError(f"{name} run must contain only valid-mode requirement tests")
        req_id = str(row.get("requirement_id", ""))
        if not req_id or req_id in candidate_rows:
            raise FallbackSelectionError(f"Missing or duplicate requirement ID in {name} manifest: {req_id!r}")
        rel = Path(str(row.get("test_file", "")))
        if rel.is_absolute() or ".." in rel.parts:
            raise FallbackSelectionError(f"Unsafe generated test path in {name} manifest: {rel}")
        source = (service_dir / rel).resolve()
        try:
            source.relative_to(service_dir.resolve())
        except ValueError as exc:
            raise FallbackSelectionError(f"Generated test escapes {name} run directory: {source}") from exc
        if not source.is_file():
            raise FallbackSelectionError(f"Missing generated test in {name} arm: {source}")
        candidate_rows[req_id] = {"test_file": str(rel), "source_path": source, "manifest_row": row}

    valid_results: dict[str, dict[str, Any]] = {}
    for row in results:
        if not isinstance(row, dict) or row.get("execution_context") != "valid":
            continue
        req_id = str(row.get("requirement_id", ""))
        if req_id in valid_results:
            raise FallbackSelectionError(f"Duplicate valid-service execution for requirement {req_id} in {name} arm")
        if not isinstance(row.get("passed"), bool):
            raise FallbackSelectionError(f"Missing boolean pass result for requirement {req_id} in {name} arm")
        valid_results[req_id] = row
    if set(valid_results) != set(candidate_rows):
        missing = sorted(set(candidate_rows) - set(valid_results))
        extra = sorted(set(valid_results) - set(candidate_rows))
        raise FallbackSelectionError(f"{name} valid-run set differs from generated tests; missing={missing}, extra={extra}")

    return {
        req_id: candidate_rows[req_id] | {"valid_execution": valid_results[req_id]}
        for req_id in candidate_rows
    }


def _reference_pass(row: dict[str, Any], strict: bool) -> bool:
    execution = row["valid_execution"]
    if not strict:
        return execution["passed"]
    if not execution["passed"]:
        return False
    static = source_evidence(row["source_path"].read_text(encoding="utf-8-sig"))
    return execution_evidence(static, execution.get("return_code"), execution.get("output", ""))["strict_pass"]


def select_fallback(
    traceable_run: str | Path,
    contract_run: str | Path,
    service: str,
    output_dir: str | Path,
    *, strict: bool = False,
) -> dict[str, Any]:
    """Select traceable-if-valid, else contract-if-valid, into a fresh output.

    Both input run directories must contain RESTestBench ``<service>/`` outputs
    with generation manifests, valid-reference execution results, and test
    source files. Existing output directories are rejected to prevent a stale
    or mixed selection from being mistaken for a new result.
    """
    trace_dir = Path(traceable_run).resolve()
    contract_dir = Path(contract_run).resolve()
    out_dir = Path(output_dir).resolve()
    if trace_dir == contract_dir:
        raise FallbackSelectionError("Traceable and contract inputs must be different run directories")
    if out_dir == trace_dir or out_dir == contract_dir:
        raise FallbackSelectionError("Output directory must differ from both input run directories")
    if out_dir.exists():
        raise FallbackSelectionError(f"Output directory already exists: {out_dir}")

    trace_config, trace_config_path = _config(trace_dir, service, "traceable")
    contract_config, contract_config_path = _config(contract_dir, service, "contract")
    if trace_config["requirements"] != contract_config["requirements"]:
        raise FallbackSelectionError("Traceable and contract configs must have identical frozen requirement IDs")
    if trace_config.get("use_precise") != contract_config.get("use_precise"):
        raise FallbackSelectionError("Traceable and contract runs must use the same requirement precision setting")

    trace = _arm(trace_dir, service, "traceable")
    contract = _arm(contract_dir, service, "contract")
    if set(trace) != set(contract):
        raise FallbackSelectionError("Traceable and contract arms must cover identical requirement IDs")
    config_ids = {str(value) for value in trace_config["requirements"]}
    if set(trace) != config_ids:
        raise FallbackSelectionError("Generation manifests do not match the configs' frozen requirement IDs")

    out_dir.mkdir(parents=True)
    selected: list[dict[str, Any]] = []
    counts = {"traceable": 0, "contract_fallback": 0, "neither_valid": 0}
    for req_id in sorted(trace, key=lambda value: (not value.isdigit(), int(value) if value.isdigit() else value)):
        trace_row = trace[req_id]
        contract_row = contract[req_id]
        if _reference_pass(trace_row, strict):
            arm = "traceable"
            chosen = trace_row
        elif _reference_pass(contract_row, strict):
            arm = "contract_fallback"
            chosen = contract_row
        else:
            arm = "neither_valid"
            chosen = None
        counts[arm] += 1
        req_dir = out_dir / "generated_tests" / f"req_{req_id}"
        req_dir.mkdir(parents=True)
        rel_file = Path(chosen["test_file"]) if chosen else Path(trace_row["test_file"])
        target = req_dir / rel_file.name
        if chosen:
            shutil.copyfile(chosen["source_path"], target)
        else:
            target.write_text("# Neither candidate passed on the valid reference implementation.\n", encoding="utf-8")
        selected.append({
            "requirement_id": int(req_id) if req_id.isdigit() else req_id,
            "selection": arm,
            "test_file": str(target.relative_to(out_dir)).replace("\\", "/"),
            "source_arm": "traceable" if arm == "traceable" else "contract" if arm == "contract_fallback" else None,
            "source_sha256": _sha256(chosen["source_path"]) if chosen else None,
            "selected_valid_pass": bool(chosen),
            "traceable_valid_pass": bool(_reference_pass(trace_row, strict)),
            "contract_valid_pass": bool(_reference_pass(contract_row, strict)),
        })
    selection = {
        "tool_name": "ReqTestValidationGatedFallback",
        "service": service,
        "rule": "select traceable if it passes on the valid implementation; else contract if it passes; else score zero",
        "selection_uses_mutant_results": False,
        "reference_gate": "strict_pytest" if strict else "benchmark",
        "selection_counts": counts,
        "requirement_count": len(selected),
        "traceable_run": str(trace_dir),
        "contract_run": str(contract_dir),
        "traceable_generation_manifest_sha256": _sha256(trace_dir / service / "generation_manifest.json"),
        "contract_generation_manifest_sha256": _sha256(contract_dir / service / "generation_manifest.json"),
        "traceable_execution_results_sha256": _sha256(trace_dir / service / "execution_results.json"),
        "contract_execution_results_sha256": _sha256(contract_dir / service / "execution_results.json"),
        "traceable_config_sha256": _sha256(trace_config_path),
        "contract_config_sha256": _sha256(contract_config_path),
        "tests": selected,
    }
    (out_dir / "selection.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
    (out_dir / "generation_manifest.json").write_text(json.dumps({
        "tool_name": selection["tool_name"], "interactive": False, "tests": [
            {"requirement_id": row["requirement_id"], "service_name": service,
             "mode": "valid", "mutant_index": None, "test_file": row["test_file"],
             "generation_cost": 0.0, "selected_by_valid_execution": row["selection"]}
            for row in selected
        ]
    }, indent=2) + "\n", encoding="utf-8")
    return selection


def select_portfolio(
    candidate_runs: list[str | Path],
    service: str,
    output_dir: str | Path,
    *, strict: bool = False,
) -> dict[str, Any]:
    """Select the earliest reference-valid candidate for each requirement.

    Candidate run order is the priority order. Only the unmutated-reference
    pass bit is consulted; mutant outcomes, scores, and model outputs are not
    read. Every candidate must be a complete, paired RESTestBench run.
    """
    if len(candidate_runs) < 2:
        raise FallbackSelectionError("A portfolio requires at least two candidate runs")
    run_dirs = [Path(value).resolve() for value in candidate_runs]
    if len(set(run_dirs)) != len(run_dirs):
        raise FallbackSelectionError("Candidate run directories must be unique")
    out_dir = Path(output_dir).resolve()
    for run_dir in run_dirs:
        if out_dir == run_dir or run_dir in out_dir.parents or out_dir in run_dir.parents:
            raise FallbackSelectionError("Output directory must be separate from every candidate run")
    if out_dir.exists():
        raise FallbackSelectionError(f"Output directory already exists: {out_dir}")

    labels = [f"candidate_{index + 1}" for index in range(len(run_dirs))]
    configs: list[dict[str, Any]] = []
    config_paths: list[Path] = []
    arms: list[dict[str, dict[str, Any]]] = []
    for label, run_dir in zip(labels, run_dirs):
        config, config_path = _config(run_dir, service, label)
        configs.append(config)
        config_paths.append(config_path)
        arms.append(_arm(run_dir, service, label))

    reference_ids = configs[0]["requirements"]
    reference_precision = configs[0].get("use_precise")
    reference_id_set = {str(value) for value in reference_ids}
    for label, config, arm in zip(labels, configs, arms):
        if config["requirements"] != reference_ids:
            raise FallbackSelectionError(f"{label} config differs from the first candidate's frozen requirement IDs")
        if config.get("use_precise") != reference_precision:
            raise FallbackSelectionError("All candidate runs must use the same requirement precision setting")
        if set(arm) != reference_id_set:
            raise FallbackSelectionError(f"{label} generated test IDs do not match its frozen config")

    ordered_ids = sorted(reference_id_set, key=lambda value: (not value.isdigit(), int(value) if value.isdigit() else value))
    counts = {label: 0 for label in labels}
    counts["neither_valid"] = 0
    selected_rows: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True)
    for req_id in ordered_ids:
        chosen_index = next((idx for idx, arm in enumerate(arms) if _reference_pass(arm[req_id], strict)), None)
        chosen = arms[chosen_index][req_id] if chosen_index is not None else None
        label = labels[chosen_index] if chosen_index is not None else None
        counts[label or "neither_valid"] += 1
        req_dir = out_dir / "generated_tests" / f"req_{req_id}"
        req_dir.mkdir(parents=True)
        source_rel = Path(chosen["test_file"]) if chosen else Path(arms[0][req_id]["test_file"])
        target = req_dir / source_rel.name
        if chosen:
            shutil.copyfile(chosen["source_path"], target)
        else:
            target.write_text("# No candidate passed on the valid reference implementation.\n", encoding="utf-8")
        selected_rows.append({
            "requirement_id": int(req_id) if req_id.isdigit() else req_id,
            "selection": label or "neither_valid",
            "test_file": str(target.relative_to(out_dir)).replace("\\", "/"),
            "source_sha256": _sha256(chosen["source_path"]) if chosen else None,
            "selected_valid_pass": chosen is not None,
            "candidate_valid_passes": {arm_label: bool(_reference_pass(arm[req_id], strict))
                                       for arm_label, arm in zip(labels, arms)},
        })

    input_records = []
    for label, run_dir, config_path in zip(labels, run_dirs, config_paths):
        service_dir = run_dir / service
        input_records.append({
            "label": label,
            "run_dir": str(run_dir),
            "config_sha256": _sha256(config_path),
            "generation_manifest_sha256": _sha256(service_dir / "generation_manifest.json"),
            "execution_results_sha256": _sha256(service_dir / "execution_results.json"),
        })
    selection = {
        "tool_name": "ReqTestReferenceGatedPortfolio",
        "service": service,
        "rule": "for each requirement select the earliest candidate that passes the unmutated reference; otherwise score zero",
        "candidate_priority_order": labels,
        "selection_uses_mutant_results": False,
        "reference_gate": "strict_pytest" if strict else "benchmark",
        "selection_counts": counts,
        "requirement_count": len(selected_rows),
        "candidate_runs": input_records,
        "tests": selected_rows,
    }
    (out_dir / "selection.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
    (out_dir / "generation_manifest.json").write_text(json.dumps({
        "tool_name": selection["tool_name"],
        "interactive": False,
        "tests": [{
            "requirement_id": row["requirement_id"], "service_name": service,
            "mode": "valid", "mutant_index": None, "test_file": row["test_file"],
            "generation_cost": 0.0, "selected_by_valid_execution": row["selection"],
        } for row in selected_rows],
    }, indent=2) + "\n", encoding="utf-8")
    return selection


class SelectedSuiteTool:
    """RESTestBench plugin that replays a saved validation-gated selection."""

    test_file_name = "test_api.py"
    INTERACTIVE = False

    def __init__(self) -> None:
        import os
        configured = os.getenv("REQTEST_FALLBACK_SELECTION")
        if not configured:
            raise RuntimeError("Set REQTEST_FALLBACK_SELECTION to a selection.json created by reqtest select-fallback")
        self.selection_path = Path(configured).resolve()
        self.selection = _read_json(self.selection_path)
        self.by_id = {str(row["requirement_id"]): row for row in self.selection.get("tests", [])}

    def get_test_command(self, test_file_path: str) -> str:
        import sys
        return f'"{sys.executable}" -m pytest "{test_file_path}" -v --tb=short'

    def generate_test(self, scenario_description: str, test_file_path: str, test_dir_path: str,
                      spec_path: str, reset_script_path: str, service_base_url: str = "") -> float:
        match = re.search(r"req_(\d+)(?:\\|/|$)", str(test_dir_path))
        if not match:
            raise RuntimeError(f"Could not identify requirement ID from test directory: {test_dir_path}")
        req_id = match.group(1)
        row = self.by_id.get(req_id)
        target = Path(test_file_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not row:
            raise RuntimeError(f"No selection row for requirement {req_id}")
        if not row.get("selected_valid_pass"):
            target.write_text("# Neither candidate passed on the valid reference implementation.\n", encoding="utf-8")
            return 0.0
        source = (self.selection_path.parent / row["test_file"]).resolve()
        try:
            source.relative_to(self.selection_path.parent)
        except ValueError as exc:
            raise RuntimeError(f"Selected test escapes selection directory: {source}") from exc
        if not source.is_file():
            raise RuntimeError(f"Selected test source does not exist: {source}")
        shutil.copyfile(source, target)
        return 0.0
