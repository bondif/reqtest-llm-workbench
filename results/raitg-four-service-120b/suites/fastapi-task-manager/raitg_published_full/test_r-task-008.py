from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_existing_task_returns_200_with_correct_fields():
    post_resp = client.post("/tasks/", json={"title": "Buy milk", "description": "From the store", "completed": False})
    assert post_resp.status_code == 201
    created = post_resp.json()
    task_id = created["id"]

    get_resp = client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "Buy milk"
    assert body["description"] == "From the store"
    assert body["completed"] == False
    assert body["created_at"] is not None
    assert "updated_at" in body


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_nonexistent_task_returns_404_with_detail():
    resp = client.get("/tasks/999999")
    assert resp.status_code == 404
    body = resp.json()
    assert body["detail"] == "Task with id 999999 not found"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_task_id_zero_returns_404_or_422():
    resp = client.get("/tasks/0")
    # task_id=0 is never a valid auto-increment PK; must not return 200
    assert resp.status_code != 200
    assert resp.status_code in (404, 422)
    if resp.status_code == 404:
        body = resp.json()
        assert body["detail"] == "Task with id 0 not found"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_task_with_string_id_returns_422():
    resp = client.get("/tasks/abc")
    assert resp.status_code == 422
    body = resp.json()
    assert "detail" in body
    # detail must be a list of validation errors
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_task_minimum_id_boundary():
    post_resp = client.post("/tasks/", json={"title": "Boundary task", "description": None, "completed": False})
    assert post_resp.status_code == 201
    created = post_resp.json()
    task_id = created["id"]
    assert isinstance(task_id, int)
    assert task_id >= 1  # auto-increment PKs start at 1

    get_resp = client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "Boundary task"
    assert body["description"] is None
    assert body["completed"] == False

    # Confirm adjacent id (task_id - 1) is either missing or different
    if task_id > 1:
        adj_resp = client.get(f"/tasks/{task_id - 1}")
        if adj_resp.status_code == 200:
            assert adj_resp.json()["id"] == task_id - 1
            assert adj_resp.json()["id"] != task_id


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_retrieve_task_completed_true_reflects_correctly():
    post_resp = client.post("/tasks/", json={"title": "Done task", "description": "Already done", "completed": True})
    assert post_resp.status_code == 201
    task_id = post_resp.json()["id"]

    get_resp = client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 200
    body = get_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "Done task"
    assert body["description"] == "Already done"
    assert body["completed"] == True
    assert body["completed"] is not False
