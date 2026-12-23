from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_without_description_returns_201():
    payload = {"title": "Task without description"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Task without description"
    assert body.get("description") is None or body.get("description") == ""


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_empty_payload_returns_422():
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_with_empty_string_description_returns_2xx():
    payload = {"title": "Boundary task", "description": ""}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["title"] == "Boundary task"
    assert "description" in body or body.get("description") == ""


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_without_description_id_is_integer():
    payload = {"title": "ID check task"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert isinstance(body["id"], int)
    assert body["id"] > 0
    assert body["title"] == "ID check task"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_description_absent_vs_null_both_accepted():
    r_null = client.post("/tasks/", json={"title": "Null desc task", "description": None})
    assert r_null.status_code == 201
    body_null = r_null.json()
    assert body_null["title"] == "Null desc task"
    assert body_null.get("description") is None or body_null.get("description") == ""

    r_absent = client.post("/tasks/", json={"title": "Absent desc task"})
    assert r_absent.status_code == 201
    body_absent = r_absent.json()
    assert body_absent["title"] == "Absent desc task"
    assert body_absent.get("description") is None or body_absent.get("description") == ""
