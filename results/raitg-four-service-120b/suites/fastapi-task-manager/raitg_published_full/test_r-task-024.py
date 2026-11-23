from fastapi.testclient import TestClient
from app.main import app

def test_startup_root_endpoint_returns_exact_payload():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["message"] == "Welcome to Task Manager API"
    assert body["docs"] == "/docs"
    assert body["version"] == "1.0.0"
    assert len(body) == 3


from fastapi.testclient import TestClient
from app.main import app

def test_startup_tasks_table_exists_post_succeeds():
    client = TestClient(app)
    payload = {"title": "Startup test task", "description": "created at startup", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Startup test task"
    assert body["description"] == "created at startup"
    assert body["completed"] == False
    assert "created_at" in body


from fastapi.testclient import TestClient
from app.main import app

def test_startup_malformed_post_returns_422_not_500():
    client = TestClient(app)
    r = client.post("/tasks/", json={"description": "no title provided"})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert r.status_code != 500
    assert r.status_code != 200
    assert r.status_code != 201


from fastapi.testclient import TestClient
from app.main import app

def test_startup_get_tasks_boundary_skip0_limit1():
    client = TestClient(app)
    client.post("/tasks/", json={"title": "BVA boundary task", "completed": False})
    r = client.get("/tasks/?skip=0&limit=1")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert len(body) == 1
    item = body[0]
    assert "id" in item
    assert "title" in item
    assert "completed" in item
    assert "created_at" in item


from fastapi.testclient import TestClient
from app.main import app

def test_startup_get_tasks_limit_at_maximum_1000():
    client = TestClient(app)
    r = client.get("/tasks/?skip=0&limit=1000")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    r_over = client.get("/tasks/?skip=0&limit=1001")
    assert r_over.status_code == 422
    assert r_over.status_code != 200


from fastapi.testclient import TestClient
from app.main import app

def test_startup_get_tasks_limit_below_minimum_returns_422():
    client = TestClient(app)
    r = client.get("/tasks/?limit=0")
    assert r.status_code == 422
    assert r.status_code != 200
    body = r.json()
    assert "detail" in body
    r_min = client.get("/tasks/?limit=1")
    assert r_min.status_code == 200


from fastapi.testclient import TestClient
from app.main import app

def test_startup_task_table_schema_fields_exact():
    client = TestClient(app)
    payload = {"title": "Schema field test", "description": "desc", "completed": False}
    r_post = client.post("/tasks/", json=payload)
    assert r_post.status_code == 201
    task_id = r_post.json()["id"]
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    body = r_get.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Schema field test"
    assert body["description"] == "desc"
    assert body["completed"] == False
    assert body["updated_at"] is None
    assert isinstance(body["created_at"], str)
