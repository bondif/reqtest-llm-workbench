from app.main import app
from fastapi.testclient import TestClient

def test_consecutive_task_ids_are_strictly_increasing():
    client = TestClient(app)
    r1 = client.post("/tasks/", json={"title": "Task Alpha"})
    assert r1.status_code in (200, 201)
    id1 = r1.json()["id"]
    assert isinstance(id1, int)
    assert id1 > 0

    r2 = client.post("/tasks/", json={"title": "Task Beta"})
    assert r2.status_code in (200, 201)
    id2 = r2.json()["id"]
    assert isinstance(id2, int)
    assert id2 > id1

    r3 = client.post("/tasks/", json={"title": "Task Gamma"})
    assert r3.status_code in (200, 201)
    id3 = r3.json()["id"]
    assert isinstance(id3, int)
    assert id3 > id2

test_consecutive_task_ids_are_strictly_increasing()

from app.main import app
from fastapi.testclient import TestClient

def test_consecutive_task_ids_differ_by_exactly_one():
    client = TestClient(app)
    r1 = client.post("/tasks/", json={"title": "BVA Task First"})
    assert r1.status_code in (200, 201)
    id1 = r1.json()["id"]
    assert isinstance(id1, int)

    r2 = client.post("/tasks/", json={"title": "BVA Task Second"})
    assert r2.status_code in (200, 201)
    id2 = r2.json()["id"]
    assert isinstance(id2, int)

    assert id2 == id1 + 1, (
        f"Expected id2 == id1+1 ({id1+1}), got id2={id2}"
    )
    assert id2 - id1 == 1
    assert id2 != id1
    assert id2 > id1
    assert not (id2 < id1)
    assert not (id2 == id1)

test_consecutive_task_ids_differ_by_exactly_one()

from app.main import app
from fastapi.testclient import TestClient

def test_invalid_task_creation_returns_4xx_and_does_not_corrupt_sequence():
    client = TestClient(app)
    r_good1 = client.post("/tasks/", json={"title": "Good Task Before Bad"})
    assert r_good1.status_code in (200, 201)
    id_good1 = r_good1.json()["id"]
    assert isinstance(id_good1, int)
    assert id_good1 > 0

    r_bad = client.post("/tasks/", json={})
    assert r_bad.status_code >= 400
    assert r_bad.status_code < 500
    assert r_bad.status_code != 200
    assert r_bad.status_code != 201

    r_good2 = client.post("/tasks/", json={"title": "Good Task After Bad"})
    assert r_good2.status_code in (200, 201)
    id_good2 = r_good2.json()["id"]
    assert isinstance(id_good2, int)
    assert id_good2 > id_good1
    assert id_good2 == id_good1 + 1

test_invalid_task_creation_returns_4xx_and_does_not_corrupt_sequence()

from app.main import app
from fastapi.testclient import TestClient

def test_first_task_id_is_positive_integer():
    client = TestClient(app)
    r = client.post("/tasks/", json={"title": "First Task Ever"})
    assert r.status_code in (200, 201)
    body = r.json()
    task_id = body["id"]
    assert isinstance(task_id, int)
    assert task_id >= 1
    assert task_id != 0
    assert task_id > 0
    assert not (task_id < 1)
    assert not (task_id <= 0)

test_first_task_id_is_positive_integer()

from app.main import app
from fastapi.testclient import TestClient

def test_ids_strictly_increasing_not_merely_non_decreasing():
    client = TestClient(app)
    ids = []
    for i in range(5):
        r = client.post("/tasks/", json={"title": f"STC Task {i}"})
        assert r.status_code in (200, 201)
        task_id = r.json()["id"]
        assert isinstance(task_id, int)
        ids.append(task_id)
    for i in range(len(ids) - 1):
        assert ids[i + 1] > ids[i], (
            f"id[{i+1}]={ids[i+1]} not strictly greater than id[{i}]={ids[i]}"
        )
        assert ids[i + 1] != ids[i]
        assert not (ids[i + 1] <= ids[i])
        assert not (ids[i + 1] < ids[i])
    assert len(set(ids)) == len(ids)

test_ids_strictly_increasing_not_merely_non_decreasing()