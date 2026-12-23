from app.main import app
from fastapi.testclient import TestClient

def test_put_task_valid_full_update_returns_200_with_updated_fields():
    client = TestClient(app)
    create_resp = client.post(
        "/tasks",
        json={"title": "original title", "description": "original desc", "completed": False}
    )
    assert create_resp.status_code == 200
    task_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "updated title", "description": "updated desc", "completed": True}
    )
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "updated title"
    assert body["description"] == "updated desc"
    assert body["completed"] == True

test_put_task_valid_full_update_returns_200_with_updated_fields()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_nonexistent_id_returns_404():
    client = TestClient(app)
    resp = client.put(
        "/tasks/999999",
        json={"title": "ghost", "description": "no task", "completed": False}
    )
    assert resp.status_code == 404
    body = resp.json()
    assert "detail" in body

test_put_task_nonexistent_id_returns_404()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_title_single_character_boundary_returns_200():
    client = TestClient(app)
    create_resp = client.post(
        "/tasks",
        json={"title": "initial", "description": "desc", "completed": False}
    )
    assert create_resp.status_code == 200
    task_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "X", "description": "desc", "completed": False}
    )
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["title"] == "X"
    assert len(body["title"]) == 1
    assert body["id"] == task_id

test_put_task_title_single_character_boundary_returns_200()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_partial_fields_only_title_updated():
    client = TestClient(app)
    create_resp = client.post(
        "/tasks",
        json={"title": "old title", "description": "keep this", "completed": False}
    )
    assert create_resp.status_code == 200
    task_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "new title", "description": "keep this", "completed": False}
    )
    assert update_resp.status_code == 200
    body = update_resp.json()
    assert body["id"] == task_id
    assert body["title"] == "new title"
    assert body["description"] == "keep this"
    assert body["completed"] == False

test_put_task_partial_fields_only_title_updated()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_toggle_completed_state_transition():
    client = TestClient(app)
    create_resp = client.post(
        "/tasks",
        json={"title": "toggle task", "description": "state test", "completed": False}
    )
    assert create_resp.status_code == 200
    task_id = create_resp.json()["id"]
    assert create_resp.json()["completed"] == False

    resp1 = client.put(
        f"/tasks/{task_id}",
        json={"title": "toggle task", "description": "state test", "completed": True}
    )
    assert resp1.status_code == 200
    assert resp1.json()["completed"] == True
    assert resp1.json()["id"] == task_id

    resp2 = client.put(
        f"/tasks/{task_id}",
        json={"title": "toggle task", "description": "state test", "completed": False}
    )
    assert resp2.status_code == 200
    assert resp2.json()["completed"] == False
    assert resp2.json()["id"] == task_id

test_put_task_toggle_completed_state_transition()

from app.main import app
from fastapi.testclient import TestClient

def test_put_task_empty_title_returns_4xx():
    client = TestClient(app)
    create_resp = client.post(
        "/tasks",
        json={"title": "valid title", "description": "desc", "completed": False}
    )
    assert create_resp.status_code == 200
    task_id = create_resp.json()["id"]

    update_resp = client.put(
        f"/tasks/{task_id}",
        json={"title": "", "description": "desc", "completed": False}
    )
    assert update_resp.status_code in (400, 422)
    body = update_resp.json()
    assert "detail" in body

test_put_task_empty_title_returns_4xx()