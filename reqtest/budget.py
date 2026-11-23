"""Inspection and operator reconciliation for conservative Groq reservations."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import time

from .llm import GROQ_MODEL_LEDGER, _budget_file_lock


def _project_path(path: str | Path | None = None) -> Path:
    return Path(path or os.getenv("REQTEST_TOTAL_BUDGET_LEDGER", "results/groq-budget-total.json"))


def _effective_cap() -> float:
    return min(20.0, float(os.getenv("REQTEST_PROJECT_COST_LIMIT_USD", "20")))


def _model_spend(project_path: Path) -> float:
    paths = {Path(value).resolve() for value in GROQ_MODEL_LEDGER.values()
             if Path(value).resolve().parent == project_path.resolve().parent}
    active = os.getenv("REQTEST_BUDGET_LEDGER")
    if active:
        paths.add(Path(active).resolve())
    total = 0.0
    for path in paths:
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            total += float(record.get("total_cost_usd", 0.0))
            total += float(record.get("external_groq_cost_usd", 0.0))
    return total


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def budget_status(path: str | Path | None = None) -> dict:
    """Return committed spend, unresolved reservations, and remaining headroom."""
    project_path = _project_path(path)
    record = _load(project_path)
    committed = max(float(record.get("total_cost_usd", 0.0)), _model_spend(project_path))
    reservations = list(record.get("pending_reservations", []))
    for item in reservations:
        value = float(item.get("reserved_usd", 0.0))
        if not math.isfinite(value) or value < 0:
            raise ValueError("Budget ledger contains an invalid pending reservation")
    pending = sum(float(item.get("reserved_usd", 0.0)) for item in reservations)
    cap = _effective_cap()
    effective = committed + pending
    return {
        "provider": "Groq",
        "ledger": str(project_path),
        "committed_cost_usd": round(committed, 10),
        "pending_reservations": reservations,
        "pending_reservation_cost_usd": round(pending, 10),
        "effective_cost_usd": round(effective, 10),
        "budget_limit_usd": cap,
        "remaining_usd": round(max(0.0, cap - effective), 10),
    }


def reconcile_reservation(reservation_id: str, actual_cost_usd: float, note: str,
                          path: str | Path | None = None) -> dict:
    """Resolve an ambiguous request after operator review, preserving an audit trail."""
    actual_cost_usd = float(actual_cost_usd)
    note = note.strip()
    if not math.isfinite(actual_cost_usd) or actual_cost_usd < 0:
        raise ValueError("actual cost must be a finite nonnegative USD amount")
    if not note:
        raise ValueError("a reconciliation note is required")
    project_path = _project_path(path)
    with _budget_file_lock(project_path):
        record = _load(project_path)
        reservations = list(record.get("pending_reservations", []))
        matches = [item for item in reservations if item.get("id") == reservation_id]
        if len(matches) != 1:
            raise ValueError(f"expected one pending reservation with ID {reservation_id!r}; found {len(matches)}")
        reservation = matches[0]
        committed = max(float(record.get("total_cost_usd", 0.0)), _model_spend(project_path))
        record["total_cost_usd"] = round(committed + actual_cost_usd, 10)
        record["pending_reservations"] = [item for item in reservations if item.get("id") != reservation_id]
        history = list(record.get("reconciled_reservations", []))
        history.append({
            "id": reservation_id,
            "model": reservation.get("model"),
            "reserved_usd": float(reservation.get("reserved_usd", 0.0)),
            "actual_cost_usd": actual_cost_usd,
            "note": note,
            "reconciled_utc": datetime.now(timezone.utc).isoformat(),
        })
        record["reconciled_reservations"] = history
        _write_atomic(project_path, record)
    return budget_status(project_path)


def _write_atomic(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    for attempt in range(5):
        try:
            temporary.replace(path)
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.05 * (2 ** attempt))
