from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_valid_string_title_returns_201():
    payload = {"title": "Valid Task Title", "description": "desc", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Valid Task Title"
    assert body["completed"] == False
    assert isinstance(body["id"], int)

test_create_task_valid_string_title_returns_201()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_integer_title_returns_422():
    payload = {"title": 42, "description": "desc", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_create_task_integer_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_boolean_title_returns_422():
    payload = {"title": True, "description": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_create_task_boolean_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_null_title_returns_422():
    payload = {"title": None, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_create_task_null_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_array_title_returns_422():
    payload = {"title": ["not", "a", "string"], "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_create_task_array_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_float_title_returns_422():
    payload = {"title": 3.14, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert r.status_code != 201
    assert r.status_code != 200

test_create_task_float_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_object_title_returns_422():
    payload = {"title": {"nested": "value"}, "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)

test_create_task_object_title_returns_422()


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_task_missing_title_returns_422():
    payload = {"completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    detail_str = str(body["detail"])
    assert "title" in detail_str

test_create_task_missing_title_returns_422()
