from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_existing_task_returns_204():
    r = client.post("/tasks/", json={"title": "task_to_delete", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    del_r = client.delete(f"/tasks/{task_id}")
    assert del_r.status_code == 204
    assert del_r.content == b""


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    non_existent_id = 999999
    r = client.delete(f"/tasks/{non_existent_id}")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "not found" in body["detail"].lower()
    assert str(non_existent_id) in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_task_id_zero_returns_404():
    r = client.delete("/tasks/0")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "0" in body["detail"]
    assert "not found" in body["detail"].lower()


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_already_deleted_task_returns_404():
    r = client.post("/tasks/", json={"title": "double_delete_task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    first = client.delete(f"/tasks/{task_id}")
    assert first.status_code == 204
    second = client.delete(f"/tasks/{task_id}")
    assert second.status_code == 404
    body = second.json()
    assert "detail" in body
    assert str(task_id) in body["detail"]
    assert "not found" in body["detail"].lower()


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_adjacent_id_minus_one_returns_404():
    r = client.post("/tasks/", json={"title": "boundary_task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    adjacent_id = task_id - 1
    del_r = client.delete(f"/tasks/{adjacent_id}")
    assert del_r.status_code == 404
    body = del_r.json()
    assert "detail" in body
    assert "not found" in body["detail"].lower()
    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    client.delete(f"/tasks/{task_id}")


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_delete_nonexistent_exact_status_code_not_200_not_204():
    r = client.delete("/tasks/888888")
    assert r.status_code == 404
    assert r.status_code != 200
    assert r.status_code != 204
    assert r.status_code != 400
    assert r.status_code != 500
    body = r.json()
    assert body["detail"] == "Task with id 888888 not found"
