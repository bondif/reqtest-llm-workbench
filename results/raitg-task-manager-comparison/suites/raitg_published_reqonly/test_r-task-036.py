from app.main import app
from fastapi.testclient import TestClient

def test_filter_completed_true_returns_only_completed_tasks():
    client = TestClient(app)
    r1 = client.post("/tasks/", json={"title": "done task", "completed": True})
    assert r1.status_code == 201
    r2 = client.post("/tasks/", json={"title": "pending task", "completed": False})
    assert r2.status_code == 201
    r = client.get("/tasks/?completed=true")
    assert r.status_code == 200
    tasks = r.json()
    assert isinstance(tasks, list)
    assert len(tasks) >= 1
    for task in tasks:
        assert task["completed"] == True
    titles = [t["title"] for t in tasks]
    assert "done task" in titles
    assert "pending task" not in titles

test_filter_completed_true_returns_only_completed_tasks()

from app.main import app
from fastapi.testclient import TestClient

def test_filter_completed_false_returns_only_incomplete_tasks():
    client = TestClient(app)
    r1 = client.post("/tasks/", json={"title": "finished item", "completed": True})
    assert r1.status_code == 201
    r2 = client.post("/tasks/", json={"title": "open item", "completed": False})
    assert r2.status_code == 201
    r = client.get("/tasks/?completed=false")
    assert r.status_code == 200
    tasks = r.json()
    assert isinstance(tasks, list)
    assert len(tasks) >= 1
    for task in tasks:
        assert task["completed"] == False
    titles = [t["title"] for t in tasks]
    assert "open item" in titles
    assert "finished item" not in titles

test_filter_completed_false_returns_only_incomplete_tasks()

from app.main import app
from fastapi.testclient import TestClient

def test_filter_completed_true_with_no_completed_tasks_returns_empty_list():
    client = TestClient(app)
    # Use a fresh app instance to control state
    from fastapi.testclient import TestClient as TC
    import importlib, app.main as m
    importlib.reload(m)
    fresh_client = TC(m.app)
    r_post = fresh_client.post("/tasks/", json={"title": "only incomplete", "completed": False})
    assert r_post.status_code == 201
    r = fresh_client.get("/tasks/?completed=true")
    assert r.status_code == 200
    tasks = r.json()
    assert tasks == []

test_filter_completed_true_with_no_completed_tasks_returns_empty_list()

from app.main import app
from fastapi.testclient import TestClient
import importlib, app.main as _m

def test_filter_completed_false_with_no_incomplete_tasks_returns_empty_list():
    importlib.reload(_m)
    client = TestClient(_m.app)
    r_post = client.post("/tasks/", json={"title": "all done", "completed": True})
    assert r_post.status_code == 201
    r = client.get("/tasks/?completed=false")
    assert r.status_code == 200
    tasks = r.json()
    assert tasks == []

test_filter_completed_false_with_no_incomplete_tasks_returns_empty_list()

from app.main import app
from fastapi.testclient import TestClient

def test_filter_completed_invalid_value_returns_4xx():
    client = TestClient(app)
    r = client.get("/tasks/?completed=maybe")
    assert r.status_code != 200
    assert 400 <= r.status_code <= 499

test_filter_completed_invalid_value_returns_4xx()

from app.main import app
from fastapi.testclient import TestClient
import importlib, app.main as _m2

def test_no_filter_returns_all_tasks_regardless_of_completed_status():
    importlib.reload(_m2)
    client = TestClient(_m2.app)
    r1 = client.post("/tasks/", json={"title": "task A done", "completed": True})
    assert r1.status_code == 201
    r2 = client.post("/tasks/", json={"title": "task B open", "completed": False})
    assert r2.status_code == 201
    r = client.get("/tasks/")
    assert r.status_code == 200
    tasks = r.json()
    assert isinstance(tasks, list)
    assert len(tasks) >= 2
    completed_flags = [t["completed"] for t in tasks]
    assert True in completed_flags
    assert False in completed_flags

test_no_filter_returns_all_tasks_regardless_of_completed_status()

from fastapi.testclient import TestClient
import importlib, app.main as _m3

def test_filter_completed_true_exact_count_matches_seeded_data():
    importlib.reload(_m3)
    client = TestClient(_m3.app)
    ra = client.post("/tasks/", json={"title": "comp1", "completed": True})
    assert ra.status_code == 201
    rb = client.post("/tasks/", json={"title": "comp2", "completed": True})
    assert rb.status_code == 201
    rc = client.post("/tasks/", json={"title": "incomp1", "completed": False})
    assert rc.status_code == 201
    r = client.get("/tasks/?completed=true")
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 2
    for t in tasks:
        assert t["completed"] == True
    titles = sorted([t["title"] for t in tasks])
    assert titles == ["comp1", "comp2"]

test_filter_completed_true_exact_count_matches_seeded_data()