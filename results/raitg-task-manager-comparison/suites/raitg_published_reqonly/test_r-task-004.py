from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_returns_200_and_json_array():
    payload = {"title": "EP Task", "description": "EP desc"}
    post_r = client.post("/tasks/", json=payload)
    assert post_r.status_code == 201
    created_id = post_r.json()["id"]

    r = client.get("/tasks/")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    ids = [t["id"] for t in body]
    assert created_id in ids
    match = next(t for t in body if t["id"] == created_id)
    assert match["title"] == "EP Task"
    assert match["description"] == "EP desc"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_invalid_skip_returns_422():
    r = client.get("/tasks/?skip=abc")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_invalid_limit_returns_422():
    r = client.get("/tasks/?limit=xyz")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_limit_1_returns_exactly_one_item():
    client.post("/tasks/", json={"title": "BVA Task A", "description": "a"})
    client.post("/tasks/", json={"title": "BVA Task B", "description": "b"})

    r = client.get("/tasks/?skip=0&limit=1")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert len(body) == 1
    item = body[0]
    assert "id" in item
    assert "title" in item


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_limit_0_returns_empty_array():
    client.post("/tasks/", json={"title": "BVA Zero Task", "description": "z"})

    r = client.get("/tasks/?limit=0")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert len(body) == 0


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_skip_beyond_count_returns_empty_array():
    client.post("/tasks/", json={"title": "DT Task 1", "description": "d1"})
    client.post("/tasks/", json={"title": "DT Task 2", "description": "d2"})

    r = client.get("/tasks/?skip=10000&limit=100")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)
    assert len(body) == 0


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_list_tasks_skip_and_limit_pagination_exact():
    t1 = client.post("/tasks/", json={"title": "Page T1", "description": "p1"})
    t2 = client.post("/tasks/", json={"title": "Page T2", "description": "p2"})
    t3 = client.post("/tasks/", json={"title": "Page T3", "description": "p3"})
    assert t1.status_code == 201
    assert t2.status_code == 201
    assert t3.status_code == 201

    all_r = client.get("/tasks/?skip=0&limit=100")
    assert all_r.status_code == 200
    all_tasks = all_r.json()
    assert isinstance(all_tasks, list)

    page_r = client.get("/tasks/?skip=1&limit=1")
    assert page_r.status_code == 200
    page_body = page_r.json()
    assert isinstance(page_body, list)
    assert len(page_body) == 1
    assert page_body[0]["id"] == all_tasks[1]["id"]
