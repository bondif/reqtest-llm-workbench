from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_persists_and_get_returns_it():
    payload = {"title": "Buy groceries", "description": "Milk and eggs"}
    r_post = client.post("/tasks/", json=payload)
    assert r_post.status_code == 201
    body = r_post.json()
    assert body["title"] == "Buy groceries"
    assert body["description"] == "Milk and eggs"
    assert body["id"] is not None
    task_id = body["id"]
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    assert get_body["title"] == "Buy groceries"
    assert get_body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_missing_title_returns_422():
    payload = {"description": "No title provided"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1
    fields = [err.get("loc", []) for err in body["detail"]]
    title_missing = any("title" in loc for loc in fields)
    assert title_missing is True


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_boundary_title_lengths():
    # Boundary: title length == 1 (minimum valid)
    r_min = client.post("/tasks/", json={"title": "X", "description": ""})
    assert r_min.status_code == 201
    body_min = r_min.json()
    assert body_min["title"] == "X"
    assert body_min["id"] is not None

    # Boundary: title length == 0 (empty string, below minimum)
    r_empty = client.post("/tasks/", json={"title": "", "description": ""})
    assert r_empty.status_code == 422
    body_empty = r_empty.json()
    assert "detail" in body_empty


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_state_transition_not_started():
    payload = {"title": "Initial state task", "description": "Check default state"}
    r_post = client.post("/tasks/", json=payload)
    assert r_post.status_code == 201
    body = r_post.json()
    assert body["title"] == "Initial state task"
    task_id = body["id"]
    # Default completed/done state must be False (not started)
    completed_val = body.get("completed", body.get("done", False))
    assert completed_val is False
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    completed_get = get_body.get("completed", get_body.get("done", False))
    assert completed_get is False
    assert get_body["title"] == "Initial state task"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_invalid_json_body_returns_422():
    # Decision: no body at all
    r_no_body = client.post("/tasks/", content=b"", headers={"Content-Type": "application/json"})
    assert r_no_body.status_code == 422
    assert r_no_body.status_code != 200
    assert r_no_body.status_code != 201

    # Decision: null JSON value
    r_null = client.post("/tasks/", json=None)
    assert r_null.status_code == 422
    assert r_null.status_code != 200
    assert r_null.status_code != 201
    body_null = r_null.json()
    assert "detail" in body_null
