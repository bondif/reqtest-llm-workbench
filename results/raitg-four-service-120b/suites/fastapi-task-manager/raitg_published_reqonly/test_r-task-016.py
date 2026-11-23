from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_omits_completed_defaults_to_false():
    payload = {"title": "Default completed test"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert "completed" in body
    assert body["completed"] is False
    assert body["completed"] != True


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_explicit_completed_true_not_overridden():
    payload = {"title": "Explicit completed true", "completed": True}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert "completed" in body
    assert body["completed"] is True
    assert body["completed"] != False


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_minimal_payload_completed_field_present_and_false():
    payload = {"title": "Minimal payload task"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    assert r.status_code != 422
    assert r.status_code != 500
    body = r.json()
    assert isinstance(body, dict)
    assert "completed" in body
    assert body["completed"] is False
    assert body["completed"] == False
    assert body["title"] == "Minimal payload task"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_post_task_explicit_completed_false_preserved_not_double_negated():
    payload = {"title": "Explicit completed false", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert "completed" in body
    assert body["completed"] is False
    assert body["completed"] != True
    assert body["completed"] == False
