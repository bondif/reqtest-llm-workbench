from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_well_within_max_length_returns_201():
    short_title = "A" * 10
    payload = {"title": short_title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == short_title

test_task_title_well_within_max_length_returns_201()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_at_exact_max_length_returns_201():
    max_title = "B" * 200
    payload = {"title": max_title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert len(body["title"]) == 200
    assert body["title"] == max_title

test_task_title_at_exact_max_length_returns_201()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_one_over_max_length_returns_422():
    over_title = "C" * 201
    payload = {"title": over_title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

test_task_title_one_over_max_length_returns_422()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_one_under_max_length_returns_201():
    near_max_title = "D" * 199
    payload = {"title": near_max_title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert len(body["title"]) == 199
    assert body["title"] == near_max_title

test_task_title_one_under_max_length_returns_201()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_far_exceeds_max_length_returns_422():
    long_title = "E" * 500
    payload = {"title": long_title}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    assert r.status_code != 200
    assert r.status_code != 201
    body = r.json()
    assert "detail" in body
    details = body["detail"]
    assert isinstance(details, list)
    assert len(details) >= 1
    locs = [str(d) for d in details]
    assert any("title" in loc for loc in locs)

test_task_title_far_exceeds_max_length_returns_422()

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_task_title_empty_string_returns_422():
    payload = {"title": ""}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

test_task_title_empty_string_returns_422()