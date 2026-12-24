import os, sys, socket
socket.setdefaulttimeout(10)
from pathlib import Path as _Path
_results = next(parent for parent in _Path(__file__).resolve().parents if parent.name == "results")
SUT = str(_results / "raitg-four-app-comparison" / "suts" / "sut3_flaskr")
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

import tempfile, pytest
from flaskr import create_app
from flaskr.db import get_db as _get_db, init_db as _init_db

_DATA_SQL = open(os.path.join(SUT, "tests", "data.sql"), "rb").read().decode("utf8")
_SCHEMA_SQL = open(os.path.join(SUT, "flaskr", "schema.sql"), "rb").read().decode("utf8")
_INSTANCE_DB = os.path.join(SUT, "instance", "flaskr.sqlite")

def _reset_instance_db():
    import sqlite3
    os.makedirs(os.path.dirname(_INSTANCE_DB), exist_ok=True)
    con = sqlite3.connect(_INSTANCE_DB)
    con.executescript(_SCHEMA_SQL)
    con.executescript(_DATA_SQL)
    con.commit()
    con.close()

_reset_instance_db()  # equivalent of `flask init-db` for tests using the default DB

@pytest.fixture(autouse=True)
def _fresh_instance_db():
    _reset_instance_db()
    yield

@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()
    a = create_app({"TESTING": True, "DATABASE": db_path})
    with a.app_context():
        _init_db()
        _get_db().executescript(_DATA_SQL)
    yield a
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

class _AuthActions:
    def __init__(self, client):
        self._client = client
    def login(self, username="test", password="test"):
        return self._client.post("/auth/login", data={"username": username, "password": password})
    def logout(self):
        return self._client.get("/auth/logout")

@pytest.fixture
def auth(client):
    return _AuthActions(client)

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
import os as _os, tempfile as _tempfile
from flaskr import create_app as _create_app
from flaskr.db import get_db as _get_db, init_db as _init_db
_db_fd, _db_path = _tempfile.mkstemp(prefix="reqtest-flaskr-", suffix=".sqlite")
_os.close(_db_fd)
_sut_app = _create_app({"TESTING": True, "DATABASE": _db_path})
with _sut_app.app_context():
    _init_db()
_reqtest_client = _sut_app.test_client()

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
