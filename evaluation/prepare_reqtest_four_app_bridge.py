"""Add a hermetic requests-to-in-process-service bridge for RAITG's four public SUTs."""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/raitg-four-app-comparison"
HARNESS = RESULT / "official-harness"

BRIDGE = r'''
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
'''


def main() -> None:
    for sut in sorted(HARNESS.iterdir()):
        if not sut.is_dir():
            continue
        conftest = sut / "conftest.py"
        original = conftest.read_text(encoding="utf-8")
        if "_inprocess_request" in original:
            continue
        if sut.name == "sut1_httpbin":
            client_setup = "from app import app as _sut_app\n_reqtest_client = _sut_app.test_client()\n"
        elif sut.name == "sut2_fastapi_restful":
            client_setup = "from main import app as _sut_app\nfrom fastapi.testclient import TestClient as _TC\n_reqtest_client = _TC(_sut_app)\n"
        elif sut.name == "sut3_flaskr":
            client_setup = r'''import os as _os, tempfile as _tempfile
from flaskr import create_app as _create_app
from flaskr.db import get_db as _get_db, init_db as _init_db
_db_fd, _db_path = _tempfile.mkstemp(prefix="reqtest-flaskr-", suffix=".sqlite")
_os.close(_db_fd)
_sut_app = _create_app({"TESTING": True, "DATABASE": _db_path})
with _sut_app.app_context():
    _init_db()
_reqtest_client = _sut_app.test_client()
'''
        elif sut.name == "sut4_fastapi_task_manager":
            client_setup = "from app.main import app as _sut_app\nfrom fastapi.testclient import TestClient as _TC\n_reqtest_client = _TC(_sut_app)\n"
        else:
            continue
        conftest.write_text(original + "\n# ReqTest in-process HTTP bridge\n" + client_setup + BRIDGE,
                            encoding="utf-8")
    print("Prepared in-process requests bridge for all four benchmark services.")


if __name__ == "__main__":
    main()
