import os, sys, socket
socket.setdefaulttimeout(10)
from pathlib import Path as _Path
_results = next(parent for parent in _Path(__file__).resolve().parents if parent.name == "results")
SUT = str(_results / "raitg-four-app-comparison" / "suts" / "sut2_fastapi_restful")
if SUT not in sys.path:
    sys.path.insert(0, SUT)
HARNESS = os.path.dirname(os.path.abspath(__file__))
if HARNESS not in sys.path:
    sys.path.insert(0, HARNESS)
# v2 hermeticity (2026-09-10): generated units create cwd-relative files (sqlite:///./x.db);
# run every pytest process in a fresh temp cwd so no file state leaks between runs. The SUT
# is importable via sys.path (above); shims use absolute paths.
if __name__ == "conftest" and not os.environ.get("RAITG_KEEP_CWD"):
    import tempfile as _tf
    os.chdir(_tf.mkdtemp(prefix="raitg_cwd_"))

import shutil, tempfile, pytest
_PRISTINE = os.path.join(HARNESS, "_pristine_players.db")
_TMPDB = os.path.join(tempfile.mkdtemp(prefix="sut2db_"), "players.db")
shutil.copy(_PRISTINE, _TMPDB)
os.environ["STORAGE_PATH"] = _TMPDB

@pytest.fixture(autouse=True)
def _fresh_db():
    shutil.copy(_PRISTINE, _TMPDB)
    yield

# ---- known-good selection (env KG_FILE: lines "filename::testname") ----
import os as _os
_kg = None
_kg_files = None
_kgf = _os.environ.get("KG_FILE")
if _kgf:
    _kg = set()
    for _line in open(_kgf):
        _line = _line.strip()
        if _line:
            _kg.add(_line)
    _kg_files = {l.split("::", 1)[0] for l in _kg}


def pytest_ignore_collect(collection_path, config):
    if _kg is None:
        return None
    p = collection_path
    if p.name.startswith("test_") and p.suffix == ".py" and p.name not in _kg_files:
        return True
    return None


def pytest_collection_modifyitems(config, items):
    if _kg is None:
        return
    keep, drop = [], []
    for it in items:
        key = _os.path.basename(str(it.fspath)) + "::" + it.name
        (keep if key in _kg else drop).append(it)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep

# ReqTest in-process HTTP bridge
from main import app as _sut_app
from fastapi.testclient import TestClient as _TC
_reqtest_client = _TC(_sut_app)

import requests as _requests
from urllib.parse import urlsplit, parse_qsl
_ORIGINAL_REQUEST = _requests.sessions.Session.request
def _as_requests_response(response, url):
    result = _requests.Response()
    result.status_code = response.status_code
    result.headers.update(dict(response.headers))
    result.url = url
    result._content = getattr(response, "content", None)
    if result._content is None:
        result._content = response.get_data()
    result.encoding = getattr(response, "charset", None) or "utf-8"
    result.reason = getattr(response, "reason", "")
    return result
def _inprocess_request(session, method, url, **kwargs):
    parsed = urlsplit(str(url))
    target_url = parsed.path or "/"
    if parsed.query:
        target_url += "?" + parsed.query
    kwargs.pop("timeout", None)
    kwargs.pop("allow_redirects", None)
    kwargs.pop("verify", None)
    kwargs.pop("proxies", None)
    kwargs.pop("cert", None)
    kwargs.pop("stream", None)
    kwargs.pop("auth", None)
    headers = kwargs.pop("headers", {}) or {}
    params = kwargs.pop("params", None)
    if params:
        from urllib.parse import urlencode
        query = urlencode(params, doseq=True)
        target_url += ("&" if "?" in target_url else "?") + query
    if hasattr(_reqtest_client, "request"):
        response = _reqtest_client.request(method.upper(), target_url, headers=headers, **kwargs)
    else:
        response = _reqtest_client.open(target_url, method=method.upper(), headers=headers, **kwargs)
    return _as_requests_response(response, str(url))
_requests.sessions.Session.request = _inprocess_request
