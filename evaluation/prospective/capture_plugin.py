"""A pytest plugin recording executed assertion-site lines and test outcomes."""
import json
import os
from pathlib import Path
import sys
import pytest


EXECUTED = set()
REPORTS = []
TARGET = Path(os.environ["REQTEST_TEST_SOURCE"]).resolve()


def tracer(frame, event, arg):
    if event == "line" and frame.f_code.co_filename == str(TARGET):
        EXECUTED.add(frame.f_lineno)
    return tracer


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        yield
    finally:
        sys.settrace(previous)


def pytest_runtest_logreport(report):
    REPORTS.append({"nodeid": report.nodeid, "when": report.when,
                    "outcome": report.outcome, "wasxfail": bool(getattr(report, "wasxfail", False)),
                    "assertion_failure": report.failed and "AssertionError" in report.longreprtext})


def pytest_collectreport(report):
    if report.failed:
        REPORTS.append({"nodeid": report.nodeid, "when": "collect", "outcome": "failed",
                        "wasxfail": False, "assertion_failure": False})


def pytest_sessionfinish(session, exitstatus):
    Path(os.environ["REQTEST_CAPTURE_PATH"]).write_text(json.dumps({
        "collected": session.testscollected, "executed_lines": sorted(EXECUTED), "reports": REPORTS,
    }), encoding="utf-8")
