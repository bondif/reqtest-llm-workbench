from app.main import app
from fastapi.testclient import TestClient

def test_create_task_valid_title_returns_201():
    client = TestClient(app)
    payload = {"title": "Buy groceries"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["title"] == "Buy groceries"


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_missing_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    locs = [str(err.get("loc", "")) for err in body["detail"]]
    assert any("title" in loc for loc in locs)


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_empty_string_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": ""})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_null_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": None})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_title_only_no_other_fields_returns_201():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": "Minimal task"})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Minimal task"
    assert "id" in body
    assert body["id"] is not None


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_whitespace_only_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": " "})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
