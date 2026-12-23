from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_only_title_preserves_other_fields():
    create_resp = client.post("/tasks/", json={
        "title": "Original Title",
        "description": "Original Desc",
        "completed": False
    })
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    update_resp = client.put(f"/tasks/{task_id}", json={"title": "New Title"})
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "New Title"
    assert body["description"] == "Original Desc"
    assert body["completed"] == False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_nonexistent_task_returns_404():
    resp = client.put("/tasks/999999", json={"title": "Ghost"})
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body
    assert "999999" in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_title_at_max_boundary_100_chars():
    create_resp = client.post("/tasks/", json={
        "title": "Boundary Test Task",
        "description": "desc",
        "completed": False
    })
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    title_100 = "A" * 100
    resp_100 = client.put(f"/tasks/{task_id}", json={"title": title_100})
    assert resp_100.status_code == 200
    assert resp_100.json()["title"] == title_100
    assert len(resp_100.json()["title"]) == 100

    title_101 = "A" * 101
    resp_101 = client.put(f"/tasks/{task_id}", json={"title": title_101})
    assert resp_101.status_code == 422


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_empty_body_leaves_all_fields_unchanged():
    create_resp = client.post("/tasks/", json={
        "title": "Stable Task",
        "description": "Stable Desc",
        "completed": True
    })
    assert create_resp.status_code == 201
    original = create_resp.json()
    task_id = original["id"]

    update_resp = client.put(f"/tasks/{task_id}", json={})
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "Stable Task"
    assert body["description"] == "Stable Desc"
    assert body["completed"] == True


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_sequential_state_transitions():
    create_resp = client.post("/tasks/", json={
        "title": "Sequential Task",
        "description": "Initial Desc",
        "completed": False
    })
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    resp1 = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert resp1.status_code == 200
    b1 = resp1.json()
    assert b1["completed"] == True
    assert b1["title"] == "Sequential Task"
    assert b1["description"] == "Initial Desc"

    resp2 = client.put(f"/tasks/{task_id}", json={"description": "Updated"})
    assert resp2.status_code == 200
    b2 = resp2.json()
    assert b2["completed"] == True
    assert b2["title"] == "Sequential Task"
    assert b2["description"] == "Updated"

    get_resp = client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 200
    final = get_resp.json()
    assert final["completed"] == True
    assert final["description"] == "Updated"
    assert final["title"] == "Sequential Task"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_only_completed_field_preserves_title_and_description():
    create_resp = client.post("/tasks/", json={
        "title": "Bool Test Task",
        "description": "Bool Desc",
        "completed": False
    })
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]
    assert create_resp.json()["completed"] == False

    update_resp = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["completed"] == True
    assert body["title"] == "Bool Test Task"
    assert body["description"] == "Bool Desc"
    assert body["id"] == task_id


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_partial_update_title_at_min_boundary_1_char():
    create_resp = client.post("/tasks/", json={
        "title": "Min Boundary Task",
        "description": None,
        "completed": False
    })
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    resp_1 = client.put(f"/tasks/{task_id}", json={"title": "X"})
    assert resp_1.status_code == 200
    assert resp_1.json()["title"] == "X"
    assert len(resp_1.json()["title"]) == 1

    resp_0 = client.put(f"/tasks/{task_id}", json={"title": ""})
    assert resp_0.status_code == 422
