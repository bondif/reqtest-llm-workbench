from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_task_without_description_returns_201():
    payload = {"title": "Task without description"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert isinstance(body["id"], int)
    assert body["title"] == "Task without description"
    assert body["description"] is None
    assert body["completed"] is False


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_task_missing_title_returns_422():
    payload = {}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_task_description_explicit_null_returns_201():
    payload = {"title": "Null description task", "description": None}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["description"] is None
    assert body["title"] == "Null description task"
    assert body["completed"] is False
    assert isinstance(body["id"], int)


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_task_description_present_vs_absent_decision_table():
    r1 = client.post("/tasks/", json={"title": "With desc", "description": "some detail"})
    assert r1.status_code == 201
    b1 = r1.json()
    assert b1["description"] == "some detail"
    assert b1["title"] == "With desc"
    assert b1["completed"] is False

    r2 = client.post("/tasks/", json={"title": "Without desc"})
    assert r2.status_code == 201
    b2 = r2.json()
    assert b2["description"] is None
    assert b2["title"] == "Without desc"
    assert b2["completed"] is False

    assert isinstance(b1["id"], int)
    assert isinstance(b2["id"], int)
    assert b1["id"] != b2["id"]


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_post_task_description_at_max_length_boundary():
    desc_500 = "x" * 500
    r_ok = client.post("/tasks/", json={"title": "BVA max", "description": desc_500})
    assert r_ok.status_code == 201
    assert r_ok.json()["description"] == desc_500

    desc_501 = "x" * 501
    r_over = client.post("/tasks/", json={"title": "BVA over", "description": desc_501})
    assert r_over.status_code == 422

    r_absent = client.post("/tasks/", json={"title": "BVA absent"})
    assert r_absent.status_code == 201
    assert r_absent.json()["description"] is None
