from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_existing_task_returns_200():
    r_create = client.post("/tasks/", json={"title": "Test Task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    r = client.get(f"/tasks/{task_id}")
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == task_id
    assert body["title"] == "Test Task"
    assert body["completed"] == False

test_get_existing_task_returns_200()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_nonexistent_task_returns_404_with_detail():
    r = client.get("/tasks/999999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert body["detail"] == "Task with id 999999 not found"

test_get_nonexistent_task_returns_404_with_detail()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_task_id_zero_returns_404():
    r = client.get("/tasks/0")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert body["detail"] == "Task with id 0 not found"

test_get_task_id_zero_returns_404()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_task_id_one_beyond_last_created_returns_404():
    r_create = client.post("/tasks/", json={"title": "Boundary Task", "completed": False})
    assert r_create.status_code == 201
    n = r_create.json()["id"]
    r_exists = client.get(f"/tasks/{n}")
    assert r_exists.status_code == 200
    r_missing = client.get(f"/tasks/{n + 1}")
    assert r_missing.status_code == 404
    body = r_missing.json()
    assert body["detail"] == f"Task with id {n + 1} not found"

test_get_task_id_one_beyond_last_created_returns_404()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_deleted_task_returns_404():
    r_create = client.post("/tasks/", json={"title": "To Delete", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    r_del = client.delete(f"/tasks/{task_id}")
    assert r_del.status_code == 204
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 404
    body = r_get.json()
    assert body["detail"] == f"Task with id {task_id} not found"

test_get_deleted_task_returns_404()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def test_get_task_response_not_200_for_missing_id():
    r = client.get("/tasks/1")
    assert r.status_code == 404
    assert r.status_code != 200
    assert r.status_code != 400
    assert r.status_code != 500
    body = r.json()
    assert body["detail"] == "Task with id 1 not found"

test_get_task_response_not_200_for_missing_id()