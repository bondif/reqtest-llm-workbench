from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_returns_200_with_json_content_type():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert "application/json" in r.headers["content-type"]

test_openapi_json_returns_200_with_json_content_type()

from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_payload_contains_required_openapi_keys():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, dict)
    assert "openapi" in body
    assert body["openapi"].startswith("3.")
    assert "info" in body
    assert isinstance(body["info"], dict)
    assert len(body["info"]) > 0
    assert "paths" in body
    assert isinstance(body["paths"], dict)
    assert len(body["paths"]) > 0

test_openapi_json_payload_contains_required_openapi_keys()

from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_info_title_and_version_match_app_config():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    assert body["info"]["title"] == "Task Manager API"
    assert body["info"]["version"] == "1.0.0"

test_openapi_json_info_title_and_version_match_app_config()

from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_post_method_returns_405():
    client = TestClient(app)
    r = client.post("/openapi.json")
    assert r.status_code == 405

test_openapi_json_post_method_returns_405()

from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_paths_includes_tasks_endpoints():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert "/tasks/" in paths
    assert "/tasks/{task_id}" in paths

test_openapi_json_paths_includes_tasks_endpoints()

from fastapi.testclient import TestClient
from app.main import app

def test_nonexistent_schema_path_returns_404_not_200():
    client = TestClient(app)
    r = client.get("/openapi.yaml")
    assert r.status_code == 404
    assert r.status_code != 200

test_nonexistent_schema_path_returns_404_not_200()

from fastapi.testclient import TestClient
from app.main import app

def test_openapi_json_openapi_version_field_is_exactly_3x():
    client = TestClient(app)
    r = client.get("/openapi.json")
    assert r.status_code == 200
    openapi_version = r.json()["openapi"]
    assert isinstance(openapi_version, str)
    assert len(openapi_version) > 0
    assert openapi_version.startswith("3.")
    assert not openapi_version.startswith("2.")

test_openapi_json_openapi_version_field_is_exactly_3x()