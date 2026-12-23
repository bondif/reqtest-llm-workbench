from app.main import app
from fastapi.testclient import TestClient

def test_create_task_valid_payload_returns_201_with_body():
    client = TestClient(app)
    payload = {"title": "Buy groceries"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["title"] == "Buy groceries"
    assert body["completed"] == False
    assert body["completed"] is not True

test_create_task_valid_payload_returns_201_with_body()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_missing_title_returns_4xx():
    client = TestClient(app)
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert r.status_code != 201
    assert r.status_code != 200

test_create_task_missing_title_returns_4xx()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_single_char_title_boundary_returns_201():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": "A"})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "A"
    assert body["completed"] == False
    assert "id" in body
    assert isinstance(body["id"], int) or isinstance(body["id"], str)

test_create_task_single_char_title_boundary_returns_201()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_empty_string_title_returns_4xx():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": ""})
    assert r.status_code != 201
    assert r.status_code != 200
    assert r.status_code >= 400
    assert r.status_code < 500

test_create_task_empty_string_title_returns_4xx()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_no_body_returns_4xx():
    client = TestClient(app)
    r = client.post("/tasks/")
    assert r.status_code == 422
    assert r.status_code != 201
    body = r.json()
    assert "detail" in body

test_create_task_no_body_returns_4xx()

from app.main import app
from fastapi.testclient import TestClient

def test_create_task_completed_field_is_exactly_false_not_none():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": "Check defaults"})
    assert r.status_code == 201
    body = r.json()
    assert "completed" in body
    assert body["completed"] is False
    assert body["completed"] != None
    assert body["completed"] != 0
    assert body["completed"] != ""
    assert body["title"] == "Check defaults"

test_create_task_completed_field_is_exactly_false_not_none()