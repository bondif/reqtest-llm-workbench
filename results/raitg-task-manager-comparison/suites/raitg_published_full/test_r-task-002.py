from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_valid_title_returns_201():
    payload = {"title": "Buy groceries", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Buy groceries"
    assert body["completed"] == False
    assert "id" in body
    assert "created_at" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_missing_title_returns_422():
    payload = {"completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    # Confirm at least one error references the title field
    fields = [err.get("loc", []) for err in body["detail"]]
    title_mentioned = any("title" in loc for loc in fields)
    assert title_mentioned == True


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_empty_string_title_returns_422():
    payload = {"title": "", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    fields = [err.get("loc", []) for err in body["detail"]]
    title_mentioned = any("title" in loc for loc in fields)
    assert title_mentioned == True


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_single_char_title_returns_201():
    payload = {"title": "X", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "X"
    assert isinstance(body["id"], int)


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_null_title_returns_422():
    payload = {"title": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    # Ensure the error is not a 201 or any 2xx
    assert r.status_code != 201
    assert r.status_code != 200
