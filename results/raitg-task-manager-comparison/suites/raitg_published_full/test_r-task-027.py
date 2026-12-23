from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_idempotent_same_payload_twice_returns_identical_response():
    r = client.post("/tasks/", json={"title": "Idempotent Task", "description": "desc", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    body = {"title": "Updated Title", "description": "Updated desc", "completed": True}

    r1 = client.put(f"/tasks/{task_id}", json=body)
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["id"] == task_id
    assert d1["title"] == "Updated Title"
    assert d1["description"] == "Updated desc"
    assert d1["completed"] == True

    r2 = client.put(f"/tasks/{task_id}", json=body)
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["id"] == task_id
    assert d2["title"] == "Updated Title"
    assert d2["description"] == "Updated desc"
    assert d2["completed"] == True

    assert d1["id"] == d2["id"]
    assert d1["title"] == d2["title"]
    assert d1["description"] == d2["description"]
    assert d1["completed"] == d2["completed"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_nonexistent_task_returns_404_idempotently():
    missing_id = 999999
    body = {"title": "Ghost Task", "completed": False}

    r1 = client.put(f"/tasks/{missing_id}", json=body)
    assert r1.status_code == 404
    d1 = r1.json()
    assert "detail" in d1
    assert str(missing_id) in d1["detail"]

    r2 = client.put(f"/tasks/{missing_id}", json=body)
    assert r2.status_code == 404
    d2 = r2.json()
    assert "detail" in d2
    assert str(missing_id) in d2["detail"]

    assert d1["detail"] == d2["detail"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_idempotent_with_only_title_field_boundary():
    r = client.post("/tasks/", json={"title": "Original", "description": "orig desc", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    body = {"title": "X"}  # min_length=1 boundary

    r1 = client.put(f"/tasks/{task_id}", json=body)
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["id"] == task_id
    assert d1["title"] == "X"
    assert d1["completed"] == False

    r2 = client.put(f"/tasks/{task_id}", json=body)
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["id"] == task_id
    assert d2["title"] == "X"
    assert d2["completed"] == False

    assert d1["title"] == d2["title"]
    assert d1["completed"] == d2["completed"]
    assert d1["id"] == d2["id"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_idempotent_state_transition_completed_flag():
    r = client.post("/tasks/", json={"title": "STC Task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    assert r.json()["completed"] == False

    body = {"title": "STC Task", "completed": True}

    for _ in range(3):
        rp = client.put(f"/tasks/{task_id}", json=body)
        assert rp.status_code == 200
        dp = rp.json()
        assert dp["id"] == task_id
        assert dp["completed"] == True
        assert dp["title"] == "STC Task"

    rg = client.get(f"/tasks/{task_id}")
    assert rg.status_code == 200
    dg = rg.json()
    assert dg["id"] == task_id
    assert dg["completed"] == True
    assert dg["title"] == "STC Task"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_idempotent_title_at_max_length_boundary():
    r = client.post("/tasks/", json={"title": "Boundary Task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    max_title = "A" * 100
    assert len(max_title) == 100
    body = {"title": max_title}

    r1 = client.put(f"/tasks/{task_id}", json=body)
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["id"] == task_id
    assert d1["title"] == max_title
    assert len(d1["title"]) == 100

    r2 = client.put(f"/tasks/{task_id}", json=body)
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["id"] == task_id
    assert d2["title"] == max_title
    assert len(d2["title"]) == 100

    assert d1["title"] == d2["title"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_title_exceeds_max_length_returns_422():
    r = client.post("/tasks/", json={"title": "Valid Task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]

    over_max_title = "B" * 101
    assert len(over_max_title) == 101
    body = {"title": over_max_title}

    r1 = client.put(f"/tasks/{task_id}", json=body)
    assert r1.status_code == 422

    r2 = client.put(f"/tasks/{task_id}", json=body)
    assert r2.status_code == 422

    # Confirm the task was NOT mutated by the invalid requests
    rg = client.get(f"/tasks/{task_id}")
    assert rg.status_code == 200
    assert rg.json()["title"] == "Valid Task"


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_put_idempotent_decision_table_all_fields_vs_no_fields():
    r1 = client.post("/tasks/", json={"title": "DT Task One", "description": "d1", "completed": False})
    assert r1.status_code == 201
    id1 = r1.json()["id"]

    r2 = client.post("/tasks/", json={"title": "DT Task Two", "description": "d2", "completed": False})
    assert r2.status_code == 201
    id2 = r2.json()["id"]

    full_body = {"title": "All Fields", "description": "full desc", "completed": True}
    pa1 = client.put(f"/tasks/{id1}", json=full_body)
    assert pa1.status_code == 200
    assert pa1.json()["title"] == "All Fields"
    assert pa1.json()["completed"] == True

    pa2 = client.put(f"/tasks/{id1}", json=full_body)
    assert pa2.status_code == 200
    assert pa2.json()["title"] == "All Fields"
    assert pa2.json()["completed"] == True
    assert pa1.json()["title"] == pa2.json()["title"]
    assert pa1.json()["completed"] == pa2.json()["completed"]

    empty_body = {}
    pb1 = client.put(f"/tasks/{id2}", json=empty_body)
    assert pb1.status_code == 200
    assert pb1.json()["title"] == "DT Task Two"
    assert pb1.json()["completed"] == False

    pb2 = client.put(f"/tasks/{id2}", json=empty_body)
    assert pb2.status_code == 200
    assert pb2.json()["title"] == "DT Task Two"
    assert pb2.json()["completed"] == False
    assert pb1.json()["title"] == pb2.json()["title"]
    assert pb1.json()["completed"] == pb2.json()["completed"]
