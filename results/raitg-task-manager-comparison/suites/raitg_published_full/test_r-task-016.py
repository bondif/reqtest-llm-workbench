from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_omit_completed_defaults_to_false():
    payload = {"title": "Default completed test"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] == False
    assert body["title"] == "Default completed test"
    assert isinstance(body["id"], int)
    assert "created_at" in body

test_post_task_omit_completed_defaults_to_false()

from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_explicit_completed_true_is_not_overridden():
    payload = {"title": "Already done", "completed": True}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] == True
    assert body["title"] == "Already done"
    assert isinstance(body["id"], int)

test_post_task_explicit_completed_true_is_not_overridden()

from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_explicit_completed_false_round_trips_correctly():
    payload = {"title": "Explicit false task", "completed": False}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] == False
    assert body["title"] == "Explicit false task"
    assert isinstance(body["id"], int)
    assert body["completed"] is False

test_post_task_explicit_completed_false_round_trips_correctly()

from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_omit_completed_persisted_value_is_false():
    payload = {"title": "Persistence check"}
    r_post = client.post("/tasks/", json=payload)
    assert r_post.status_code == 201
    created = r_post.json()
    assert created["completed"] == False
    task_id = created["id"]
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    fetched = r_get.json()
    assert fetched["id"] == task_id
    assert fetched["completed"] == False
    assert fetched["title"] == "Persistence check"

test_post_task_omit_completed_persisted_value_is_false()

from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_missing_title_returns_422():
    r = client.post("/tasks/", json={})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body

test_post_task_missing_title_returns_422()

from fastapi.testclient import TestClient
from app.main import app
import app.database as _db
import app.models as _models

_models.Base.metadata.create_all(bind=_db.engine)
client = TestClient(app)

def test_post_task_omit_completed_response_fields_exact():
    payload = {"title": "DT task", "description": "desc text"}
    r = client.post("/tasks/", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] is False
    assert body["completed"] == False
    assert body["title"] == "DT task"
    assert body["description"] == "desc text"
    assert isinstance(body["id"], int)
    assert body["id"] > 0
    assert body["created_at"] is not None

test_post_task_omit_completed_response_fields_exact()