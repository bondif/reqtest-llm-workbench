from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_creation_returns_auto_generated_integer_id():
    payload = {"title": "Buy groceries", "description": "Milk and eggs"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    task_id = body["id"]
    assert isinstance(task_id, int)
    assert task_id >= 1
    assert body["title"] == "Buy groceries"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_client_supplied_id_is_ignored():
    payload = {"id": 99999, "title": "Ignore my id", "description": "Server must override"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert "id" in body
    server_id = body["id"]
    assert isinstance(server_id, int)
    assert server_id != 99999
    assert server_id >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_consecutive_tasks_receive_distinct_incrementing_ids():
    r1 = client.post("/tasks/", json={"title": "Task Alpha", "description": "First"})
    assert r1.status_code in (200, 201)
    body1 = r1.json()
    assert "id" in body1
    id_1 = body1["id"]
    assert isinstance(id_1, int)
    assert id_1 >= 1

    r2 = client.post("/tasks/", json={"title": "Task Beta", "description": "Second"})
    assert r2.status_code in (200, 201)
    body2 = r2.json()
    assert "id" in body2
    id_2 = body2["id"]
    assert isinstance(id_2, int)
    assert id_2 >= 1

    assert id_1 != id_2
    assert id_2 == id_1 + 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_creation_without_description_still_gets_integer_id():
    payload = {"title": "Minimal task"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert "id" in body
    task_id = body["id"]
    assert isinstance(task_id, int)
    assert task_id >= 1
    assert body["title"] == "Minimal task"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_missing_title_returns_4xx_not_5xx():
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    assert r.status_code != 200
    assert r.status_code != 201
    assert r.status_code < 500
    body = r.json()
    assert "detail" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_three_tasks_all_have_unique_ids():
    ids = []
    for i in range(3):
        r = client.post("/tasks/", json={"title": f"Task {i}", "description": f"Desc {i}"})
        assert r.status_code in (200, 201)
        body = r.json()
        assert "id" in body
        task_id = body["id"]
        assert isinstance(task_id, int)
        assert task_id >= 1
        ids.append(task_id)
    assert len(set(ids)) == 3
    assert ids[1] == ids[0] + 1
    assert ids[2] == ids[1] + 1
