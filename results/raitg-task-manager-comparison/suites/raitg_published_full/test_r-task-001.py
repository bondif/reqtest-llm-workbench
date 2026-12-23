from app.main import app
from fastapi.testclient import TestClient

def test_create_task_valid_payload_returns_201_with_body():
    client = TestClient(app)
    payload = {"title": "Buy groceries", "description": "Milk and eggs"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Buy groceries"
    assert body["description"] == "Milk and eggs"
    assert body["completed"] == False
    assert "created_at" in body


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_missing_title_returns_422():
    client = TestClient(app)
    payload = {"description": "No title provided"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_title_min_length_1_returns_201():
    client = TestClient(app)
    payload = {"title": "A"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "A"
    assert body["completed"] == False
    assert isinstance(body["id"], int)


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_title_max_length_100_returns_201():
    client = TestClient(app)
    title_100 = "x" * 100
    payload = {"title": title_100}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == title_100
    assert len(body["title"]) == 100
    assert body["completed"] == False


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_title_length_101_returns_422():
    client = TestClient(app)
    title_101 = "x" * 101
    payload = {"title": title_101}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_completed_defaults_to_false():
    client = TestClient(app)
    payload = {"title": "Default completed test"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] == False
    assert body["completed"] is not True
    assert "id" in body
    assert body["title"] == "Default completed test"


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_empty_string_title_returns_422():
    client = TestClient(app)
    payload = {"title": ""}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422


from app.main import app
from fastapi.testclient import TestClient

def test_create_task_response_id_is_unique_across_calls():
    client = TestClient(app)
    r1 = client.post("/tasks/", json={"title": "Task Alpha"})
    r2 = client.post("/tasks/", json={"title": "Task Beta"})
    assert r1.status_code == 201
    assert r2.status_code == 201
    b1 = r1.json()
    b2 = r2.json()
    assert b1["id"] != b2["id"]
    assert b1["title"] == "Task Alpha"
    assert b2["title"] == "Task Beta"
    assert b1["completed"] == False
    assert b2["completed"] == False
