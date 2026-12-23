from app.main import app
from fastapi.testclient import TestClient

def test_root_get_returns_200_with_exact_payload():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["message"] == "Welcome to Task Manager API"
    assert body["docs"] == "/docs"
    assert body["version"] == "1.0.0"
    assert len(body) == 3

test_root_get_returns_200_with_exact_payload()

from app.main import app
from fastapi.testclient import TestClient

def test_root_post_returns_405_method_not_allowed():
    client = TestClient(app)
    r = client.post("/")
    assert r.status_code == 405
    assert r.status_code != 200

test_root_post_returns_405_method_not_allowed()

from app.main import app
from fastapi.testclient import TestClient

def test_root_response_version_constant_exact():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["version"] == "1.0.0"
    assert body["version"] != "1.0.1"
    assert body["version"] != "0.9.9"
    assert body["version"] != "2.0.0"

test_root_response_version_constant_exact()

from app.main import app
from fastapi.testclient import TestClient

def test_root_response_payload_keys_exact_set():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert set(body.keys()) == {"message", "docs", "version"}
    assert "message" in body
    assert "docs" in body
    assert "version" in body

test_root_response_payload_keys_exact_set()

from app.main import app
from fastapi.testclient import TestClient

def test_root_get_returns_not_4xx_not_5xx():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert r.status_code != 199
    assert r.status_code != 201
    assert r.status_code != 404
    assert r.status_code != 500

test_root_get_returns_not_4xx_not_5xx()

from app.main import app
from fastapi.testclient import TestClient

def test_root_message_exact_string_not_partial():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["message"] == "Welcome to Task Manager API"
    assert body["message"] != "Welcome to Task Manager"
    assert body["message"] != ""
    assert body["docs"] == "/docs"
    assert body["docs"] != "docs"
    assert body["docs"] != "/doc"

test_root_message_exact_string_not_partial()