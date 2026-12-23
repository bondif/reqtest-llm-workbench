from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_typical_long_text_accepted():
    description = "A" * 200
    payload = {"title": "Long Desc Task", "description": description, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] == description
    assert isinstance(body["id"], int)
    assert body["title"] == "Long Desc Task"
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_1000_chars_accepted():
    description = "B" * 1000
    payload = {"title": "Max Req Desc", "description": description, "completed": False}
    r = client.post("/tasks/", json=payload)
    # R-TASK-032 requires HTTP 2xx for 1000-char description
    # Current schema max_length=500 will cause 422 — this test documents the gap
    assert r.status_code == 201, (
        f"R-TASK-032 FAIL: expected 201 for 1000-char description, got {r.status_code}. "
        f"Schema max_length=500 violates the requirement."
    )
    body = r.json()
    assert body["description"] == description
    assert len(body["description"]) == 1000


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_at_schema_boundary_500_chars_accepted():
    description = "C" * 500
    payload = {"title": "Boundary 500", "description": description, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] == description
    assert len(body["description"]) == 500
    assert body["title"] == "Boundary 500"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_499_chars_accepted():
    description = "D" * 499
    payload = {"title": "Boundary 499", "description": description, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] == description
    assert len(body["description"]) == 499
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_501_chars_rejected_by_schema():
    description = "E" * 501
    payload = {"title": "Over Schema Limit", "description": description, "completed": False}
    r = client.post("/tasks/", json=payload)
    # Schema max_length=500 means 501 chars must be rejected with 422
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    # Ensure detail is a non-empty list of validation errors
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_none_accepted():
    payload = {"title": "No Description", "description": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] is None
    assert body["title"] == "No Description"
    assert body["completed"] == False
    assert isinstance(body["id"], int)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_task_description_empty_string_accepted():
    payload = {"title": "Empty Desc", "description": "", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] == ""
    assert len(body["description"]) == 0
    assert body["title"] == "Empty Desc"
