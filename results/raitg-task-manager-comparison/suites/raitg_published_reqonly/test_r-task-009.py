from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_existing_task_returns_200():
    payload = {"title": "EP positive task", "description": "desc"}
    post_r = client.post("/tasks", json=payload)
    assert post_r.status_code == 201 or post_r.status_code == 200
    task_id = post_r.json()["id"]
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["id"] == task_id
    assert body["title"] == "EP positive task"
    assert body["description"] == "desc"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_nonexistent_task_returns_404_with_detail():
    r = client.get("/tasks/999999999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert body["detail"] == "Task not found"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_task_id_zero_returns_404():
    r = client.get("/tasks/0")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert body["detail"] == "Task not found"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_deleted_task_returns_404():
    post_r = client.post("/tasks", json={"title": "to delete", "description": "bye"})
    assert post_r.status_code in (200, 201)
    task_id = post_r.json()["id"]
    del_r = client.delete(f"/tasks/{task_id}")
    assert del_r.status_code in (200, 204)
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 404
    body = get_r.json()
    assert "detail" in body
    assert body["detail"] == "Task not found"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_get_task_id_one_above_max_created_returns_404():
    post_r = client.post("/tasks", json={"title": "boundary anchor", "description": "x"})
    assert post_r.status_code in (200, 201)
    max_id = post_r.json()["id"]
    r = client.get(f"/tasks/{max_id + 1}")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert body["detail"] == "Task not found"
