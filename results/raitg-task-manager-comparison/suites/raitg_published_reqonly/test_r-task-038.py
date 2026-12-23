from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_ignores_body_id_uses_url_id():
    post_r = client.post("/tasks", json={"title": "Original Task", "description": "desc", "completed": False})
    assert post_r.status_code == 201
    real_id = post_r.json()["id"]
    fake_id = 99999
    assert real_id != fake_id
    put_r = client.put(
        f"/tasks/{real_id}",
        json={"id": fake_id, "title": "Updated Task", "description": "updated desc", "completed": True}
    )
    assert put_r.status_code == 200
    put_body = put_r.json()
    assert put_body["id"] == real_id
    assert put_body["id"] != fake_id
    assert put_body["title"] == "Updated Task"
    assert put_body["completed"] == True
    get_r = client.get(f"/tasks/{real_id}")
    assert get_r.status_code == 200
    assert get_r.json()["id"] == real_id
    ghost_r = client.get(f"/tasks/{fake_id}")
    assert ghost_r.status_code == 404

test_put_ignores_body_id_uses_url_id()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_nonexistent_task_returns_404():
    nonexistent_id = 999999
    put_r = client.put(
        f"/tasks/{nonexistent_id}",
        json={"id": nonexistent_id, "title": "Ghost Task", "description": "nope", "completed": False}
    )
    assert put_r.status_code == 404
    get_r = client.get(f"/tasks/{nonexistent_id}")
    assert get_r.status_code == 404

test_put_nonexistent_task_returns_404()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_body_id_matches_url_id_still_updates():
    post_r = client.post("/tasks", json={"title": "Boundary Task", "description": "boundary", "completed": False})
    assert post_r.status_code == 201
    real_id = post_r.json()["id"]
    put_r = client.put(
        f"/tasks/{real_id}",
        json={"id": real_id, "title": "Boundary Updated", "description": "boundary updated", "completed": True}
    )
    assert put_r.status_code == 200
    put_body = put_r.json()
    assert put_body["id"] == real_id
    assert put_body["title"] == "Boundary Updated"
    assert put_body["description"] == "boundary updated"
    assert put_body["completed"] == True
    get_r = client.get(f"/tasks/{real_id}")
    assert get_r.status_code == 200
    get_body = get_r.json()
    assert get_body["id"] == real_id
    assert get_body["title"] == "Boundary Updated"
    assert get_body["completed"] == True

test_put_body_id_matches_url_id_still_updates()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_body_id_ignored_original_task_unchanged_at_fake_id():
    post_r = client.post("/tasks", json={"title": "DT Task", "description": "dt", "completed": False})
    assert post_r.status_code == 201
    real_id = post_r.json()["id"]
    body_fake_id = 88888
    assert real_id != body_fake_id
    put_r = client.put(
        f"/tasks/{real_id}",
        json={"id": body_fake_id, "title": "DT Updated", "description": "dt updated", "completed": False}
    )
    assert put_r.status_code == 200
    assert put_r.json()["id"] == real_id
    assert put_r.json()["id"] != body_fake_id
    assert put_r.json()["title"] == "DT Updated"
    fake_get = client.get(f"/tasks/{body_fake_id}")
    assert fake_get.status_code == 404
    real_get = client.get(f"/tasks/{real_id}")
    assert real_get.status_code == 200
    assert real_get.json()["title"] == "DT Updated"
    assert real_get.json()["id"] == real_id

test_put_body_id_ignored_original_task_unchanged_at_fake_id()