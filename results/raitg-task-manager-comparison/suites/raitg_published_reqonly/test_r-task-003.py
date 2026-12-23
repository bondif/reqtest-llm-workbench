from app.main import app
from fastapi.testclient import TestClient

def test_post_task_valid_string_title_returns_201():
    client = TestClient(app)
    payload = {"title": "Buy groceries"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["title"] == "Buy groceries"

test_post_task_valid_string_title_returns_201()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_integer_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": 42})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert body["detail"] != []

test_post_task_integer_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_boolean_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": True})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_post_task_boolean_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_null_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": None})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert body["detail"] != []

test_post_task_null_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_array_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": ["a", "b"]})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_post_task_array_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_object_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": {"name": "task"}})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_post_task_object_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_numeric_string_title_is_accepted():
    client = TestClient(app)
    r_str = client.post("/tasks/", json={"title": "42"})
    assert r_str.status_code == 201
    body = r_str.json()
    assert body["title"] == "42"
    r_int = client.post("/tasks/", json={"title": 42})
    assert r_int.status_code == 422

test_post_task_numeric_string_title_is_accepted()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_float_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": 3.14})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert body["detail"] != []

test_post_task_float_title_returns_422()

from app.main import app
from fastapi.testclient import TestClient

def test_post_task_missing_title_returns_422():
    client = TestClient(app)
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

test_post_task_missing_title_returns_422()