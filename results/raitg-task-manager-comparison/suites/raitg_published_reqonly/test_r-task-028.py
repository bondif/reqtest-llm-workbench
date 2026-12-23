from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_idempotent_second_call_returns_404():
    create_resp = client.post("/tasks", json={"title": "idempotent task", "description": "test"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    first_delete = client.delete(f"/tasks/{task_id}")
    assert first_delete.status_code == 200

    second_delete = client.delete(f"/tasks/{task_id}")
    assert second_delete.status_code == 404
    assert second_delete.status_code != 200
    assert second_delete.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    never_existed_id = 99999999
    resp = client.delete(f"/tasks/{never_existed_id}")
    assert resp.status_code == 404
    assert resp.status_code != 200
    assert resp.status_code != 204
    assert resp.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_delete_idempotent_third_call_still_returns_404():
    create_resp = client.post("/tasks", json={"title": "boundary task", "description": "bva"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    first = client.delete(f"/tasks/{task_id}")
    assert first.status_code == 200

    second = client.delete(f"/tasks/{task_id}")
    assert second.status_code == 404

    third = client.delete(f"/tasks/{task_id}")
    assert third.status_code == 404
    assert third.status_code != 200
    assert third.status_code != 500
