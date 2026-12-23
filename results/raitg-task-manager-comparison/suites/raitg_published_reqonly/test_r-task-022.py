from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_task_persists_valid_update():
    post_r = client.post("/tasks", json={"title": "Original Title", "description": "Original Desc"})
    assert post_r.status_code == 201
    task_id = post_r.json()["id"]

    put_r = client.put(f"/tasks/{task_id}", json={"title": "Updated Title", "description": "Updated Desc"})
    assert put_r.status_code == 200
    put_body = put_r.json()
    assert put_body["title"] == "Updated Title"
    assert put_body["description"] == "Updated Desc"
    assert put_body["id"] == task_id

    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    get_body = get_r.json()
    assert get_body["title"] == "Updated Title"
    assert get_body["description"] == "Updated Desc"
    assert get_body["id"] == task_id


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_nonexistent_task_returns_404():
    put_r = client.put("/tasks/999999", json={"title": "Ghost", "description": "No task here"})
    assert put_r.status_code == 404
    assert put_r.status_code != 200
    assert put_r.status_code != 201
    assert put_r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_task_title_single_char_boundary_persists():
    post_r = client.post("/tasks", json={"title": "Initial", "description": "desc"})
    assert post_r.status_code == 201
    task_id = post_r.json()["id"]

    put_r = client.put(f"/tasks/{task_id}", json={"title": "A", "description": "desc"})
    assert put_r.status_code == 200
    assert put_r.json()["title"] == "A"
    assert len(put_r.json()["title"]) == 1

    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    assert get_r.json()["title"] == "A"
    assert len(get_r.json()["title"]) == 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_task_state_transition_old_value_replaced():
    post_r = client.post("/tasks", json={"title": "State-Before", "description": "old desc"})
    assert post_r.status_code == 201
    task_id = post_r.json()["id"]

    put_r = client.put(f"/tasks/{task_id}", json={"title": "State-After", "description": "new desc"})
    assert put_r.status_code == 200

    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["title"] == "State-After"
    assert body["title"] != "State-Before"
    assert body["description"] == "new desc"
    assert body["description"] != "old desc"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_task_missing_required_field_returns_422():
    post_r = client.post("/tasks", json={"title": "ToUpdate", "description": "desc"})
    assert post_r.status_code == 201
    task_id = post_r.json()["id"]

    put_r = client.put(f"/tasks/{task_id}", json={})
    assert put_r.status_code == 422
    assert put_r.status_code != 200
    assert put_r.status_code != 201
    assert put_r.status_code != 500


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_put_task_multiple_sequential_updates_last_wins():
    post_r = client.post("/tasks", json={"title": "Original", "description": "desc"})
    assert post_r.status_code == 201
    task_id = post_r.json()["id"]

    put1 = client.put(f"/tasks/{task_id}", json={"title": "First Update", "description": "desc1"})
    assert put1.status_code == 200
    assert put1.json()["title"] == "First Update"

    put2 = client.put(f"/tasks/{task_id}", json={"title": "Second Update", "description": "desc2"})
    assert put2.status_code == 200
    assert put2.json()["title"] == "Second Update"

    get_r = client.get(f"/tasks/{task_id}")
    assert get_r.status_code == 200
    body = get_r.json()
    assert body["title"] == "Second Update"
    assert body["title"] != "First Update"
    assert body["description"] == "desc2"
