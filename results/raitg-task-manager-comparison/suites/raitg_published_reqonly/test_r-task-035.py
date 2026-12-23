from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_delete_all_tasks_leaves_empty_list():
    titles = ["Task Alpha", "Task Beta", "Task Gamma"]
    created_ids = []
    for title in titles:
        r = client.post("/tasks/", json={"title": title, "description": "", "completed": False})
        assert r.status_code == 201 or r.status_code == 200
        created_ids.append(r.json()["id"])
    r_list = client.get("/tasks/")
    assert r_list.status_code == 200
    all_ids = [t["id"] for t in r_list.json()]
    for tid in all_ids:
        r_del = client.delete(f"/tasks/{tid}")
        assert r_del.status_code == 200
    r_final = client.get("/tasks/")
    assert r_final.status_code == 200
    assert r_final.json() == []

test_delete_all_tasks_leaves_empty_list()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    r_list = client.get("/tasks/")
    assert r_list.status_code == 200
    existing_ids = {t["id"] for t in r_list.json()}
    phantom_id = 999999
    assert phantom_id not in existing_ids
    r_del = client.delete(f"/tasks/{phantom_id}")
    assert r_del.status_code == 404
    r_after = client.get("/tasks/")
    assert r_after.status_code == 200

test_delete_nonexistent_task_returns_404()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_delete_single_task_leaves_empty_list():
    r_list = client.get("/tasks/")
    assert r_list.status_code == 200
    for t in r_list.json():
        client.delete(f"/tasks/{t['id']}")
    r_create = client.post("/tasks/", json={"title": "Only Task", "description": "boundary", "completed": False})
    assert r_create.status_code in (200, 201)
    task_id = r_create.json()["id"]
    r_check = client.get("/tasks/")
    assert r_check.status_code == 200
    assert len(r_check.json()) == 1
    r_del = client.delete(f"/tasks/{task_id}")
    assert r_del.status_code == 200
    r_final = client.get("/tasks/")
    assert r_final.status_code == 200
    assert r_final.json() == []
    assert len(r_final.json()) == 0

test_delete_single_task_leaves_empty_list()

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_state_transition_empty_to_populated_to_empty():
    r0 = client.get("/tasks/")
    assert r0.status_code == 200
    for t in r0.json():
        client.delete(f"/tasks/{t['id']}")
    r_empty = client.get("/tasks/")
    assert r_empty.status_code == 200
    assert r_empty.json() == []
    r1 = client.post("/tasks/", json={"title": "First", "description": "", "completed": False})
    r2 = client.post("/tasks/", json={"title": "Second", "description": "", "completed": False})
    assert r1.status_code in (200, 201)
    assert r2.status_code in (200, 201)
    id1 = r1.json()["id"]
    id2 = r2.json()["id"]
    r_pop = client.get("/tasks/")
    assert r_pop.status_code == 200
    assert len(r_pop.json()) == 2
    rd1 = client.delete(f"/tasks/{id1}")
    assert rd1.status_code == 200
    r_mid = client.get("/tasks/")
    assert r_mid.status_code == 200
    assert len(r_mid.json()) == 1
    rd2 = client.delete(f"/tasks/{id2}")
    assert rd2.status_code == 200
    r_fin = client.get("/tasks/")
    assert r_fin.status_code == 200
    assert r_fin.json() == []

test_state_transition_empty_to_populated_to_empty()