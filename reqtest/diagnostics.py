"""Observable evidence from generated Python suites and pytest execution records.

Static assertion sites and execution outcomes are operational indicators. They
do not establish that an assertion correctly expresses a natural-language requirement.
"""
from __future__ import annotations

import ast
import re
from typing import Any


def source_evidence(source: str, requirement_id: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "nonempty": bool(source.strip()), "syntax_valid": False,
        "test_functions": 0, "assertion_sites": [], "skip_sites": 0,
        "trace_id_present": None if requirement_id is None else bool(re.search(
            rf"(?im)^\s*#\s*requirement[_ ]id\s*:\s*{re.escape(requirement_id)}\s*$", source)),
    }
    if not result["nonempty"]:
        return result
    try:
        tree = ast.parse(source)
        compile(tree, "<generated>", "exec")
    except (SyntaxError, ValueError, TypeError):
        return result
    result["syntax_valid"] = True
    result["test_functions"] = sum(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
        for node in ast.walk(tree)
    )
    sites = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            sites.add(node.lineno)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            name = node.func.attr
            if name.startswith("assert") or name == "raises":
                sites.add(node.lineno)
            if name in {"skip", "skipif", "xfail", "skipTest"}:
                result["skip_sites"] += 1
        if isinstance(node, ast.Attribute) and node.attr in {"skip", "skipif", "xfail"}:
            # Includes marker decorators without parentheses; sites are a proxy.
            if isinstance(node.value, ast.Attribute) and node.value.attr == "mark":
                result["skip_sites"] += 1
    result["assertion_sites"] = sorted(sites)
    return result


_SUMMARY_COUNT = re.compile(r"\b(\d+)\s+(passed|failed|skipped|errors?|xfailed|xpassed|deselected)\b", re.I)
_ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def pytest_summary(output: str) -> dict[str, int] | None:
    """Parse the last pytest terminal summary, never infer a pass from exit code alone."""
    for line in reversed(_ANSI.sub("", output or "").splitlines()):
        if not re.search(r"\bin\s+\d+(?:\.\d+)?s\b", line):
            continue
        counts = _SUMMARY_COUNT.findall(line)
        if counts:
            result = {key: 0 for key in ("passed", "failed", "skipped", "error", "xfailed", "xpassed", "deselected")}
            for count, key in counts:
                normalized = "error" if key.lower().startswith("error") else key.lower()
                result[normalized] = int(count)
            return result
    return None


def execution_evidence(static: dict[str, Any], returncode: int | None, output: str = "",
                       counts: dict[str, int] | None = None,
                       assertion_sites_executed: list[int] | None = None,
                       timed_out: bool = False, service_error: bool = False) -> dict[str, Any]:
    """Classify one execution; unknown evidence fails the strict gate closed."""
    counts = counts if counts is not None else pytest_summary(output)
    observed = counts or {}
    passed = observed.get("passed", 0)
    failed = observed.get("failed", 0)
    errors = observed.get("error", 0)
    skipped = observed.get("skipped", 0) + observed.get("xfailed", 0)
    strict = (returncode == 0 and counts is not None and passed > 0
              and failed == 0 and errors == 0 and observed.get("xpassed", 0) == 0
              and static["syntax_valid"] and not timed_out and not service_error)
    if service_error:
        status = "service_error"
    elif not static["nonempty"]:
        status = "empty_source"
    elif not static["syntax_valid"]:
        status = "syntax_error"
    elif timed_out or returncode == 124 or re.search(r"execution timed out|timeout expired", output, re.I):
        status = "timeout"
    elif errors or returncode == 2:
        status = "collection_or_setup_error"
    elif counts is not None and not passed and not failed and skipped:
        status = "skipped_only"
    elif returncode == 5 or (counts is not None and not passed and not failed and not errors):
        status = "no_executed_tests"
    elif strict:
        status = "reference_pass"
    elif failed and ("AssertionError" in output or re.search(r"(?m)^\s*E\s+assert\b", output)):
        status = "assertion_failure"
    elif failed:
        status = "test_failure_other"
    elif counts is None:
        status = "unknown_execution"
    else:
        status = "other_failure"
    executed = None if assertion_sites_executed is None else sorted(set(assertion_sites_executed) & set(static["assertion_sites"]))
    return {"status": status, "counts": counts, "strict_pass": bool(strict),
            "assertion_sites_executed": executed,
            "assertion_observed": None if executed is None else bool(executed),
            "assertion_failure": status == "assertion_failure"}
