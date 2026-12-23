from app.main import app
from fastapi.testclient import TestClient

def test_list_tasks_empty_db_returns_200_and_empty_array():
    client = TestClient(app)
    response = client.get("/tasks/")
    assert response.status_code == 200
    assert "application/json" in response.headers.get("content-type", "")
    body = response.json()
    assert body == []
    assert isinstance(body, list)
    assert len(body) == 0

test_list_tasks_empty_db_returns_200_and_empty_array()

from app.main import app
from fastapi.testclient import TestClient
import json

def test_list_tasks_empty_db_body_is_exactly_zero_elements():
    client = TestClient(app)
    response = client.get("/tasks/")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) == 0
    assert body == []
    raw = response.text.strip()
    assert raw == "[]"

test_list_tasks_empty_db_body_is_exactly_zero_elements()

from app.main import app
from fastapi.testclient import TestClient

def test_list_tasks_wrong_method_returns_4xx():
    client = TestClient(app)
    response = client.delete("/tasks/")
    assert response.status_code != 200
    assert response.status_code == 405
    body = response.json()
    assert body != []

test_list_tasks_wrong_method_returns_4xx()

from app.main import app
from fastapi.testclient import TestClient

def test_list_tasks_response_not_null_and_not_object():
    client = TestClient(app)
    response = client.get("/tasks/")
    assert response.status_code == 200
    body = response.json()
    assert body is not None
    assert not isinstance(body, dict)
    assert not isinstance(body, str)
    assert isinstance(body, list)
    assert body == []

test_list_tasks_response_not_null_and_not_object()