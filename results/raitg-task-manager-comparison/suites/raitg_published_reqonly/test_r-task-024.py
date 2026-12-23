import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_startup_creates_tasks_table_positive():
    client = TestClient(app)
    r = client.get("/tasks")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body, list)

test_startup_creates_tasks_table_positive()

import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_nonexistent_endpoint_returns_404_negative():
    client = TestClient(app)
    r = client.get("/nonexistent_xyz_endpoint")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert r.status_code != 200
    assert r.status_code != 500

test_nonexistent_endpoint_returns_404_negative()

import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_first_task_boundary_id_equals_one():
    client = TestClient(app)
    payload = {"title": "boundary task", "description": "bva test"}
    r = client.post("/tasks", json=payload)
    assert r.status_code in (200, 201)
    body = r.json()
    assert body["id"] == 1
    assert body["title"] == "boundary task"
    r2 = client.get("/tasks")
    assert r2.status_code == 200
    tasks = r2.json()
    assert len(tasks) == 1

test_first_task_boundary_id_equals_one()

import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_table_state_transition_empty_to_one_row():
    client = TestClient(app)
    r0 = client.get("/tasks")
    assert r0.status_code == 200
    initial = r0.json()
    assert isinstance(initial, list)
    assert len(initial) == 0
    rp = client.post("/tasks", json={"title": "stc task", "description": "state test"})
    assert rp.status_code in (200, 201)
    r1 = client.get("/tasks")
    assert r1.status_code == 200
    after = r1.json()
    assert len(after) == 1
    assert after[0]["title"] == "stc task"

test_table_state_transition_empty_to_one_row()

import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_malformed_post_returns_422_decision_table():
    client = TestClient(app)
    r = client.post("/tasks", json={})
    assert r.status_code == 422
    assert r.status_code != 200
    assert r.status_code != 500
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

test_malformed_post_returns_422_decision_table()