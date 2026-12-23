from app.main import app
from fastapi.testclient import TestClient

def test_swagger_ui_get_returns_200_with_html_content():
    client = TestClient(app)
    r = client.get("/docs")
    assert r.status_code == 200
    content_type = r.headers.get("content-type", "")
    assert "text/html" in content_type
    body = r.text
    assert "swagger-ui" in body.lower()
    assert "Task Manager API" in body

test_swagger_ui_get_returns_200_with_html_content()

from app.main import app
from fastapi.testclient import TestClient

def test_swagger_ui_post_returns_405_method_not_allowed():
    client = TestClient(app)
    r = client.post("/docs")
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404

test_swagger_ui_post_returns_405_method_not_allowed()

from app.main import app
from fastapi.testclient import TestClient

def test_swagger_ui_response_contains_openapi_json_reference():
    client = TestClient(app)
    r = client.get("/docs")
    assert r.status_code == 200
    assert r.status_code != 201
    assert r.status_code != 204
    assert r.status_code != 404
    body = r.text
    assert len(body) > 0
    assert "/openapi.json" in body
    assert "swagger-ui-bundle" in body

test_swagger_ui_response_contains_openapi_json_reference()

from app.main import app
from fastapi.testclient import TestClient

def test_swagger_ui_wrong_path_returns_404():
    client = TestClient(app)
    r = client.get("/doc")
    assert r.status_code == 404
    assert r.status_code != 200

test_swagger_ui_wrong_path_returns_404()

from app.main import app
from fastapi.testclient import TestClient

def test_swagger_ui_content_type_is_exactly_text_html():
    client = TestClient(app)
    r = client.get("/docs")
    assert r.status_code == 200
    content_type = r.headers.get("content-type", "")
    assert content_type.startswith("text/html")
    assert "application/json" not in content_type
    assert "text/plain" not in content_type

test_swagger_ui_content_type_is_exactly_text_html()