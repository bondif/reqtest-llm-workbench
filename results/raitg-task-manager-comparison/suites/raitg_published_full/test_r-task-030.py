from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_task_id_auto_generated_positive():
    payload = {"title": "Auto-id task", "description": "desc", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert isinstance(body["id"], int)
    assert body["id"] > 0
    assert body["title"] == "Auto-id task"
    assert body["completed"] == False

test_task_id_auto_generated_positive()

from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_client_supplied_id_is_ignored():
    payload = {"id": 99999, "title": "Client id task", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert isinstance(body["id"], int)
    assert body["id"] != 99999
    assert body["id"] > 0

test_client_supplied_id_is_ignored()

from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_consecutive_task_ids_are_unique():
    r1 = client.post("/tasks/", json={"title": "Task A", "completed": False})
    r2 = client.post("/tasks/", json={"title": "Task B", "completed": False})
    assert r1.status_code == 201
    assert r2.status_code == 201
    id1 = r1.json()["id"]
    id2 = r2.json()["id"]
    assert isinstance(id1, int)
    assert isinstance(id2, int)
    assert id1 > 0
    assert id2 > 0
    assert id1 != id2
    assert id2 == id1 + 1

test_consecutive_task_ids_are_unique()

from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_task_id_present_and_integer_type():
    r = client.post("/tasks/", json={"title": "Minimal task"})
    assert r.status_code == 201
    body = r.json()
    expected_keys = {"id", "title", "description", "completed", "created_at", "updated_at"}
    assert set(body.keys()) == expected_keys
    assert isinstance(body["id"], int)
    assert body["id"] > 0
    assert body["completed"] == False
    assert body["title"] == "Minimal task"

test_task_id_present_and_integer_type()

from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_missing_title_returns_422_not_201():
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "id" not in body
    assert "detail" in body

test_missing_title_returns_422_not_201()

from fastapi.testclient import TestClient
from app.main import app
import app.models as _models
import app.database as _db

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_empty_string_title_returns_422():
    r = client.post("/tasks/", json={"title": ""})
    assert r.status_code == 422
    body = r.json()
    assert "id" not in body
    assert "detail" in body

test_empty_string_title_returns_422()