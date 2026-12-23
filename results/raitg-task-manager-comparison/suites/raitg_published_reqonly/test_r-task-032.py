from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_typical_positive():
    description = 'A' * 500
    payload = {"title": "EP test task", "description": description}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] == description
    assert len(body["description"]) == 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_exactly_1000_chars_boundary():
    description = 'B' * 1000
    payload = {"title": "BVA boundary task", "description": description}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert len(body["description"]) == 1000
    assert body["description"] == description


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_999_chars_below_boundary():
    description = 'C' * 999
    payload = {"title": "BVA boundary-1 task", "description": description}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert len(body["description"]) == 999
    assert body["description"] == description


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_1001_chars_above_boundary():
    description = 'D' * 1001
    payload = {"title": "BVA boundary+1 task", "description": description}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert len(body["description"]) == 1001
    assert body["description"] == description


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_empty_string_negative():
    payload = {"title": "NEG empty desc task", "description": ""}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (400, 422)
    body = r.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_description_missing_field_negative():
    payload = {"title": "NEG missing desc task"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    detail_str = str(body["detail"])
    assert "description" in detail_str
