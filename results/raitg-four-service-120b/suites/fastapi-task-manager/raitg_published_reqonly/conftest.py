import os, sys, socket
socket.setdefaulttimeout(10)
from pathlib import Path as _Path
_results = next(parent for parent in _Path(__file__).resolve().parents if parent.name == "results")
SUT = str(_results / "raitg-four-app-comparison" / "suts" / "sut4_fastapi_task_manager")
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
import app.main as _main
import app as _pkg
import app.database as _db
_pkg.app = _main.app  # so `from app import app` yields the FastAPI instance
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base as _Base, get_db as _get_db

_TMPDB = os.path.join(tempfile.mkdtemp(prefix="sut4db_"), "test.db")
_eng = create_engine("sqlite:///" + _TMPDB, connect_args={"check_same_thread": False})
# v2: rebind the app's DEFAULT engine (a file db 'tasks.db' in the SUT dir) to a private temp
# file so units that os.remove()/drop the default db, or leave rows in it, cannot affect
# other units, other pytest processes or other mutant runs. get_db() uses SessionLocal,
# which is re-configured onto the same engine.
_APPDB = os.path.join(tempfile.mkdtemp(prefix="sut4app_"), "tasks.db")
_db.engine = create_engine("sqlite:///" + _APPDB, connect_args={"check_same_thread": False})
_db.SessionLocal.configure(bind=_db.engine)
_main.engine = _db.engine
_TSL = sessionmaker(autocommit=False, autoflush=False, bind=_eng)
_Base.metadata.create_all(bind=_eng)

def _ovr():
    db = _TSL()
    try:
        yield db
    finally:
        db.close()

def _reset_state():
    # v2 hermeticity hardening (2026-09-10): generated units that install their own
    # get_db override, call app.dependency_overrides.clear() or drop_all() must not
    # break units collected/executed after them. Re-install the harness override and
    # make sure both the harness engine and the app's default engine have the schema.
    _Base.metadata.create_all(bind=_eng)
    try:
        _Base.metadata.drop_all(bind=_db.engine)
        _Base.metadata.create_all(bind=_db.engine)
    except Exception:
        # a unit deleted/corrupted the temp db file: rebuild the engine on a fresh file
        _db.engine.dispose()
        _new = os.path.join(tempfile.mkdtemp(prefix="sut4app_"), "tasks.db")
        _db.engine = create_engine("sqlite:///" + _new, connect_args={"check_same_thread": False})
        _db.SessionLocal.configure(bind=_db.engine)
        _main.engine = _db.engine
        _Base.metadata.create_all(bind=_db.engine)
    _main.app.dependency_overrides[_get_db] = _ovr

_reset_state()

def pytest_pycollect_makemodule(module_path, parent):
    _reset_state()          # before each test module is imported (script-style units)
    return None

@pytest.fixture(autouse=True)
def _fresh_tables():
    _reset_state()
    _Base.metadata.drop_all(bind=_eng)
    _Base.metadata.create_all(bind=_eng)
    yield
    _reset_state()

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
from app.main import app as _sut_app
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
