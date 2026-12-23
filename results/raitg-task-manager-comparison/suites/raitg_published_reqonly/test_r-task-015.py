from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mark_task_complete_positive():
    r_create = client.post("/tasks", json={"title": "Test task EP", "completed": False})
    assert r_create.status_code in (200, 201)
    task = r_create.json()
    task_id = task["id"]

    r_put = client.put(f"/tasks/{task_id}", json={"title": "Test task EP", "completed": True})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["completed"] == True
    assert body["id"] == task_id
    assert body["completed"] is not False


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mark_task_complete_nonexistent_task():
    r = client.put("/tasks/999999", json={"title": "Ghost", "completed": True})
    assert r.status_code == 404
    assert r.status_code != 200
    assert r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mark_task_complete_state_transition():
    r_create = client.post("/tasks", json={"title": "STC task", "completed": False})
    assert r_create.status_code in (200, 201)
    task = r_create.json()
    task_id = task["id"]
    assert task["completed"] == False
    assert task["completed"] is not True

    r_true = client.put(f"/tasks/{task_id}", json={"title": "STC task", "completed": True})
    assert r_true.status_code == 200
    body_true = r_true.json()
    assert body_true["completed"] == True
    assert body_true["completed"] is not False

    r_false = client.put(f"/tasks/{task_id}", json={"title": "STC task", "completed": False})
    assert r_false.status_code == 200
    body_false = r_false.json()
    assert body_false["completed"] == False
    assert body_false["completed"] is not True


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mark_task_complete_false_branch():
    r_create = client.post("/tasks", json={"title": "DT task", "completed": True})
    assert r_create.status_code in (200, 201)
    task = r_create.json()
    task_id = task["id"]
    assert task["completed"] == True

    r_put = client.put(f"/tasks/{task_id}", json={"title": "DT task", "completed": False})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["completed"] == False
    assert body["completed"] is not True
    assert body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_mark_task_complete_missing_body():
    r_create = client.post("/tasks", json={"title": "NEG task", "completed": False})
    assert r_create.status_code in (200, 201)
    task = r_create.json()
    task_id = task["id"]

    r_put = client.put(f"/tasks/{task_id}", json={})
    assert r_put.status_code != 200
    assert r_put.status_code != 500
    assert 400 <= r_put.status_code <= 499
