from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_partial_update_single_field_leaves_others_unchanged():
    create_resp = client.post("/tasks", json={"title": "Original Title", "description": "Original Desc"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    put_resp = client.put(f"/tasks/{task_id}", json={"title": "Updated Title"})
    assert put_resp.status_code == 200
    body = put_resp.json()
    assert body["title"] == "Updated Title"
    assert body["description"] == "Original Desc"
    assert body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_partial_update_nonexistent_task_returns_404():
    put_resp = client.put("/tasks/999999", json={"title": "Ghost Update"})
    assert put_resp.status_code == 404
    assert put_resp.status_code != 200
    assert put_resp.status_code != 201


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_partial_update_empty_payload_leaves_all_fields_unchanged():
    create_resp = client.post("/tasks", json={"title": "BVA Title", "description": "BVA Desc"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    put_resp = client.put(f"/tasks/{task_id}", json={})
    assert put_resp.status_code in (200, 422)
    if put_resp.status_code == 200:
        body = put_resp.json()
        assert body["title"] == "BVA Title"
        assert body["description"] == "BVA Desc"
        assert body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_partial_update_all_fields_full_replacement():
    create_resp = client.post("/tasks", json={"title": "Old Title", "description": "Old Desc"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    put_resp = client.put(f"/tasks/{task_id}", json={"title": "New Title", "description": "New Desc"})
    assert put_resp.status_code == 200
    body = put_resp.json()
    assert body["title"] == "New Title"
    assert body["description"] == "New Desc"
    assert body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_partial_update_sequential_partial_writes_preserve_state():
    create_resp = client.post("/tasks", json={"title": "T1", "description": "D1"})
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    r1 = client.put(f"/tasks/{task_id}", json={"title": "T2"})
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["title"] == "T2"
    assert b1["description"] == "D1"

    r2 = client.put(f"/tasks/{task_id}", json={"description": "D2"})
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["title"] == "T2"
    assert b2["description"] == "D2"
    assert b2["id"] == task_id
