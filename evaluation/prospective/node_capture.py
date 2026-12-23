"""Additional post hoc node-level pytest evidence, isolated to the generated file."""
import json
import os
from pathlib import Path
import sys

import pytest

TARGET = str(Path(os.environ["REQTEST_TEST_SOURCE"]).resolve())
REPORTS = []
LINES = {}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    reached = set()

    def tracer(frame, event, arg):
        if event == "line" and frame.f_code.co_filename == TARGET:
            reached.add(frame.f_lineno)
        return tracer if frame.f_code.co_filename == TARGET else None

    previous = sys.gettrace()
    sys.settrace(tracer)
    try:
        yield
    finally:
        sys.settrace(previous)
        LINES[item.nodeid] = sorted(reached)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    REPORTS.append({
        "nodeid": report.nodeid, "when": report.when, "outcome": report.outcome,
        "wasxfail": bool(getattr(report, "wasxfail", False)),
        "assertion_exception": bool(call.excinfo and call.excinfo.errisinstance(AssertionError)),
    })


def pytest_sessionfinish(session, exitstatus):
    Path(os.environ["REQTEST_CAPTURE_PATH"]).write_text(
        json.dumps({"reports": REPORTS, "lines_by_node": LINES, "collected": session.testscollected}),
        encoding="utf-8",
    )
