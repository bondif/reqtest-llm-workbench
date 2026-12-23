from app.main import app
from fastapi.testclient import TestClient

def test_root_get_returns_200_with_welcome_payload():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict)
    assert len(body) > 0
    # Catch mutations that change the welcome key or value to empty/None
    values = list(body.values())
    assert any(isinstance(v, str) and len(v) > 0 for v in values)

test_root_get_returns_200_with_welcome_payload()

from app.main import app
from fastapi.testclient import TestClient

def test_root_post_returns_405_method_not_allowed():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.post("/", json={})
    # Must NOT be 200; FastAPI returns 405 for undefined methods
    assert r.status_code != 200
    assert r.status_code == 405

test_root_post_returns_405_method_not_allowed()

from app.main import app
from fastapi.testclient import TestClient

def test_root_response_content_type_is_json():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    # Body must be non-empty (catches mutations that return empty body)
    assert len(r.content) > 0
    # Confirm parseable as JSON dict
    body = r.json()
    assert isinstance(body, dict)

test_root_response_content_type_is_json()

from app.main import app
from fastapi.testclient import TestClient

def test_wrong_path_returns_404_not_200():
    client = TestClient(app, raise_server_exceptions=False)
    r = client.get("/nonexistent-endpoint-xyz")
    assert r.status_code != 200
    assert r.status_code == 404

test_wrong_path_returns_404_not_200()

from app.main import app
from fastapi.testclient import TestClient

def test_root_get_exact_status_not_201_or_204():
    client = TestClient(app)
    r = client.get("/")
    # Exact boundary: 200 only; catches mutations 200->201, 200->204, 200->199
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    assert r.status_code != 199
    assert r.status_code != 500

test_root_get_exact_status_not_201_or_204()