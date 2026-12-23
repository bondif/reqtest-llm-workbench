from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_existing_task_returns_success():
    create_resp = client.post("/tasks", json={"title": "task_to_delete"})
    assert create_resp.status_code in (200, 201)
    task_id = create_resp.json()["id"]
    del_resp = client.delete(f"/tasks/{task_id}")
    assert del_resp.status_code in (200, 204)


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    resp = client.delete("/tasks/999999")
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert body["detail"] != ""


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_same_task_twice_second_returns_404():
    create_resp = client.post("/tasks", json={"title": "boundary_task"})
    assert create_resp.status_code in (200, 201)
    task_id = create_resp.json()["id"]
    first_del = client.delete(f"/tasks/{task_id}")
    assert first_del.status_code in (200, 204)
    second_del = client.delete(f"/tasks/{task_id}")
    assert second_del.status_code == 404
    body = second_del.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_zero_id_returns_404():
    resp = client.delete("/tasks/0")
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert body["detail"] != ""


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_nonexistent_large_id_returns_404_not_other_error():
    resp = client.delete("/tasks/2147483647")
    assert resp.status_code == 404
    assert resp.status_code != 200
    assert resp.status_code != 204
    assert resp.status_code != 422
    assert resp.status_code != 500
    body = resp.json()
    assert "detail" in body
    assert body["detail"] != ""
