from fastapi.testclient import TestClient
from app.main import app

def test_put_existing_task_returns_200_not_404():
    client = TestClient(app)
    create_resp = client.post("/tasks/", json={"title": "original", "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]
    update_resp = client.put(f"/tasks/{task_id}", json={"title": "updated"})
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "updated"
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

def test_put_nonexistent_task_returns_404_exact():
    client = TestClient(app)
    resp = client.put("/tasks/999999", json={"title": "ghost"})
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert "999999" in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

def test_put_task_id_zero_returns_404():
    client = TestClient(app)
    resp = client.put("/tasks/0", json={"title": "zero"})
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert "0" in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

def test_put_task_id_one_above_max_existing_returns_404():
    client = TestClient(app)
    create_resp = client.post("/tasks/", json={"title": "boundary task", "completed": False})
    assert create_resp.status_code == 201
    max_id = create_resp.json()["id"]
    resp_exists = client.put(f"/tasks/{max_id}", json={"title": "still here"})
    assert resp_exists.status_code == 200
    resp_beyond = client.put(f"/tasks/{max_id + 1}", json={"title": "beyond"})
    assert resp_beyond.status_code == 404
    body = resp_beyond.json()
    assert str(max_id + 1) in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

def test_put_deleted_task_returns_404():
    client = TestClient(app)
    create_resp = client.post("/tasks/", json={"title": "to be deleted", "completed": False})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]
    del_resp = client.delete(f"/tasks/{task_id}")
    assert del_resp.status_code == 204
    put_resp = client.put(f"/tasks/{task_id}", json={"title": "ghost update"})
    assert put_resp.status_code == 404
    body = put_resp.json()
    assert "detail" in body
    assert str(task_id) in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

def test_put_nonexistent_vs_existent_decision_table():
    client = TestClient(app)
    create_resp = client.post("/tasks/", json={"title": "dt task", "completed": False})
    assert create_resp.status_code == 201
    real_id = create_resp.json()["id"]
    fake_id = real_id + 9999
    ok_resp = client.put(f"/tasks/{real_id}", json={"completed": True})
    assert ok_resp.status_code == 200
    ok_body = ok_resp.json()
    assert ok_body["id"] == real_id
    assert ok_body["completed"] == True
    nf_resp = client.put(f"/tasks/{fake_id}", json={"completed": True})
    assert nf_resp.status_code == 404
    nf_body = nf_resp.json()
    assert "detail" in nf_body
    assert str(fake_id) in nf_body["detail"]
