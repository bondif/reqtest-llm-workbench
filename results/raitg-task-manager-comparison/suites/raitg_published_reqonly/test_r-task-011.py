from app.main import app
from fastapi.testclient import TestClient
import json

client = TestClient(app)

def test_update_existing_task_returns_200():
    create_resp = client.post(
        "/tasks",
        json={"title": "original title", "description": "original desc"}
    )
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "updated title", "description": "updated desc"}
    )
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "updated title"
    assert body["description"] == "updated desc"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_update_nonexistent_task_returns_404():
    nonexistent_id = 999999
    resp = client.put(
        f"/tasks/{nonexistent_id}",
        json={"title": "ghost title", "description": "ghost desc"}
    )
    assert resp.status_code == 404
    assert resp.status_code != 200
    assert resp.status_code != 400
    assert resp.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_update_task_id_plus_one_returns_404():
    create_resp = client.post(
        "/tasks",
        json={"title": "boundary task", "description": "bva desc"}
    )
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    # Confirm the created id itself is valid (positive side of boundary)
    valid_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "boundary updated", "description": "bva updated"}
    )
    assert valid_resp.status_code == 200
    assert valid_resp.json()["id"] == task_id

    # id + 1 must not exist -> 404 (boundary negative side)
    boundary_resp = client.put(
        f"/tasks/{task_id + 1}",
        json={"title": "boundary+1 title", "description": "boundary+1 desc"}
    )
    assert boundary_resp.status_code == 404
    assert boundary_resp.status_code != 200


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_update_zero_id_returns_404():
    resp = client.put(
        "/tasks/0",
        json={"title": "zero id title", "description": "zero id desc"}
    )
    # id=0 should never map to a real task
    assert resp.status_code == 404
    assert resp.status_code != 200
    assert resp.status_code != 422


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_update_negative_id_returns_404_or_422():
    resp = client.put(
        "/tasks/-1",
        json={"title": "negative id title", "description": "negative id desc"}
    )
    # Negative id must never succeed
    assert resp.status_code != 200
    assert resp.status_code in (404, 422)
