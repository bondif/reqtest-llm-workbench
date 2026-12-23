from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_persists_all_fields_positive():
    r_create = client.post("/tasks/", json={"title": "original title", "description": "original desc", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_put = client.put(f"/tasks/{task_id}", json={"title": "updated title", "description": "updated desc", "completed": True})
    assert r_put.status_code == 200
    put_body = r_put.json()
    assert put_body["id"] == task_id
    assert put_body["title"] == "updated title"
    assert put_body["description"] == "updated desc"
    assert put_body["completed"] is True

    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    assert get_body["id"] == task_id
    assert get_body["title"] == "updated title"
    assert get_body["description"] == "updated desc"
    assert get_body["completed"] is True


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_nonexistent_task_returns_404():
    r = client.put("/tasks/999999", json={"title": "ghost", "completed": False})
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_title_boundary_lengths_persisted():
    r_create = client.post("/tasks/", json={"title": "seed task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    min_title = "A"
    r_put_min = client.put(f"/tasks/{task_id}", json={"title": min_title})
    assert r_put_min.status_code == 200
    assert r_put_min.json()["title"] == min_title
    r_get_min = client.get(f"/tasks/{task_id}")
    assert r_get_min.status_code == 200
    assert r_get_min.json()["title"] == min_title

    max_title = "B" * 100
    r_put_max = client.put(f"/tasks/{task_id}", json={"title": max_title})
    assert r_put_max.status_code == 200
    assert r_put_max.json()["title"] == max_title
    assert len(r_put_max.json()["title"]) == 100
    r_get_max = client.get(f"/tasks/{task_id}")
    assert r_get_max.status_code == 200
    assert r_get_max.json()["title"] == max_title
    assert len(r_get_max.json()["title"]) == 100


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_partial_update_does_not_overwrite_unset_fields():
    r_create = client.post("/tasks/", json={"title": "keep me", "description": "keep desc", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_put = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert r_put.status_code == 200
    put_body = r_put.json()
    assert put_body["completed"] is True
    assert put_body["title"] == "keep me"
    assert put_body["description"] == "keep desc"

    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    assert get_body["completed"] is True
    assert get_body["title"] == "keep me"
    assert get_body["description"] == "keep desc"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_state_transition_completed_false_true_false():
    r_create = client.post("/tasks/", json={"title": "state task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    assert r_create.json()["completed"] is False

    r_put1 = client.put(f"/tasks/{task_id}", json={"completed": True})
    assert r_put1.status_code == 200
    assert r_put1.json()["completed"] is True
    r_get1 = client.get(f"/tasks/{task_id}")
    assert r_get1.status_code == 200
    assert r_get1.json()["completed"] is True

    r_put2 = client.put(f"/tasks/{task_id}", json={"completed": False})
    assert r_put2.status_code == 200
    assert r_put2.json()["completed"] is False
    r_get2 = client.get(f"/tasks/{task_id}")
    assert r_get2.status_code == 200
    assert r_get2.json()["completed"] is False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_title_exceeds_max_length_rejected():
    r_create = client.post("/tasks/", json={"title": "original", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    over_max_title = "C" * 101
    r_put = client.put(f"/tasks/{task_id}", json={"title": over_max_title})
    assert r_put.status_code == 422

    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    assert r_get.json()["title"] == "original"
