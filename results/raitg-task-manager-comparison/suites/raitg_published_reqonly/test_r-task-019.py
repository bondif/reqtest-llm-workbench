from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_positive_200_and_schema_structure():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert isinstance(body, dict)
    assert "openapi" in body
    assert isinstance(body["openapi"], str)
    assert body["openapi"].startswith("3.")
    assert "info" in body
    assert isinstance(body["info"], dict)
    assert "paths" in body
    assert isinstance(body["paths"], dict)


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_negative_post_method_not_allowed():
    r = client.post("/openapi.json")
    assert r.status_code == 405


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_boundary_content_type_and_version_prefix():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    version = body["openapi"]
    assert isinstance(version, str)
    assert len(version) > 2
    assert version[0] == "3"
    assert version[1] == "."
    assert version[2:] != ""
    ct = r.headers.get("content-type", "")
    assert ct != ""
    assert "application/json" in ct
    info = body.get("info", {})
    assert "title" in info
    assert isinstance(info["title"], str)
    assert len(info["title"]) > 0


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_negative_nonexistent_path_returns_404():
    r = client.get("/openapi.jsox")
    assert r.status_code == 404


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_openapi_json_boundary_paths_dict_is_not_empty():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    body = r.json()
    paths = body.get("paths", {})
    assert isinstance(paths, dict)
    assert len(paths) > 0
    for path_key in paths:
        assert path_key.startswith("/")
