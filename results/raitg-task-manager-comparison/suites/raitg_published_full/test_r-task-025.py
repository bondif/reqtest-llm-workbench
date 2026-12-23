from app.main import app
from fastapi.testclient import TestClient

def test_post_tasks_returns_json_content_type():
    client = TestClient(app)
    payload = {"title": "Test Task", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert body["title"] == "Test Task"
    assert body["completed"] == False
    assert "id" in body

test_post_tasks_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_get_tasks_list_returns_json_content_type():
    client = TestClient(app)
    r = client.get("/tasks/")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert isinstance(body, list)

test_get_tasks_list_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_get_task_by_id_returns_json_content_type():
    client = TestClient(app)
    create_r = client.post("/tasks/", json={"title": "CT JSON Task", "completed": False})
    assert create_r.status_code == 201
    task_id = create_r.json()["id"]
    r = client.get(f"/tasks/{task_id}")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert body["id"] == task_id
    assert body["title"] == "CT JSON Task"

test_get_task_by_id_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_get_nonexistent_task_404_returns_json_content_type():
    client = TestClient(app)
    r = client.get("/tasks/999999")
    assert r.status_code == 404
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]

test_get_nonexistent_task_404_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_returns_json_content_type():
    client = TestClient(app)
    create_r = client.post("/tasks/", json={"title": "Original Title", "completed": False})
    assert create_r.status_code == 201
    task_id = create_r.json()["id"]
    r = client.put(f"/tasks/{task_id}", json={"title": "Updated Title"})
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert body["id"] == task_id
    assert body["title"] == "Updated Title"

test_put_task_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_delete_task_204_has_no_body():
    client = TestClient(app)
    create_r = client.post("/tasks/", json={"title": "To Delete", "completed": False})
    assert create_r.status_code == 201
    task_id = create_r.json()["id"]
    r = client.delete(f"/tasks/{task_id}")
    assert r.status_code == 204
    assert r.content == b""

test_delete_task_204_has_no_body()

from app.main import app
from fastapi.testclient import TestClient

def test_get_tasks_with_limit_boundary_1_returns_json():
    client = TestClient(app)
    client.post("/tasks/", json={"title": "BVA Task A", "completed": False})
    client.post("/tasks/", json={"title": "BVA Task B", "completed": False})
    r = client.get("/tasks/?limit=1")
    assert r.status_code == 200
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert isinstance(body, list)
    assert len(body) <= 1

test_get_tasks_with_limit_boundary_1_returns_json()

from app.main import app
from fastapi.testclient import TestClient

def test_put_nonexistent_task_404_returns_json_content_type():
    client = TestClient(app)
    r = client.put("/tasks/888888", json={"title": "Ghost Update"})
    assert r.status_code == 404
    ct = r.headers.get("content-type", "")
    assert "application/json" in ct
    body = r.json()
    assert "detail" in body
    assert "888888" in body["detail"]

test_put_nonexistent_task_404_returns_json_content_type()

from app.main import app
from fastapi.testclient import TestClient

def test_get_tasks_with_completed_filter_returns_json():
    client = TestClient(app)
    client.post("/tasks/", json={"title": "Done Task", "completed": True})
    client.post("/tasks/", json={"title": "Pending Task", "completed": False})
    r_done = client.get("/tasks/?completed=true")
    assert r_done.status_code == 200
    ct_done = r_done.headers.get("content-type", "")
    assert "application/json" in ct_done
    for task in r_done.json():
        assert task["completed"] == True
    r_pending = client.get("/tasks/?completed=false")
    assert r_pending.status_code == 200
    ct_pending = r_pending.headers.get("content-type", "")
    assert "application/json" in ct_pending
    for task in r_pending.json():
        assert task["completed"] == False

test_get_tasks_with_completed_filter_returns_json()