from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_valid_title_within_max_length():
    title = "A" * 50
    r = client.post("/tasks/", json={"title": title})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == title
    assert body["completed"] == False
    assert "id" in body
    assert isinstance(body["id"], int)


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_title_exceeds_max_length_returns_422():
    title = "B" * 200
    r = client.post("/tasks/", json={"title": title})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_title_at_exact_max_length_100_succeeds():
    title = "C" * 100
    assert len(title) == 100
    r = client.post("/tasks/", json={"title": title})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == title
    assert len(body["title"]) == 100
    assert body["completed"] == False
    assert "id" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_title_one_over_max_length_101_returns_422():
    title = "D" * 101
    assert len(title) == 101
    r = client.post("/tasks/", json={"title": title})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_title_one_under_max_length_99_succeeds():
    title = "E" * 99
    assert len(title) == 99
    r = client.post("/tasks/", json={"title": title})
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == title
    assert len(body["title"]) == 99
    assert body["completed"] == False
    assert "id" in body


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_empty_title_returns_422():
    r = client.post("/tasks/", json={"title": ""})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_missing_title_returns_422():
    r = client.post("/tasks/", json={"description": "no title here", "completed": False})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1
