from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app import models

engine_test = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)
models.Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_task_persists_get_returns_404():
    r_create = client.post("/tasks/", json={"title": "STC Task", "description": "d", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    assert isinstance(task_id, int)

    r_delete = client.delete(f"/tasks/{task_id}")
    assert r_delete.status_code == 204
    assert r_delete.content == b""

    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 404

test_delete_task_persists_get_returns_404()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app import models

engine_neg = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
NegSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_neg)
models.Base.metadata.create_all(bind=engine_neg)

def override_get_db_neg():
    db = NegSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_neg
client_neg = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    r = client_neg.delete("/tasks/999999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]

test_delete_nonexistent_task_returns_404()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app import models

engine_bva = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
BVASessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_bva)
models.Base.metadata.create_all(bind=engine_bva)

def override_get_db_bva():
    db = BVASessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_bva
client_bva = TestClient(app)

def test_delete_same_task_twice_second_returns_404():
    r_create = client_bva.post("/tasks/", json={"title": "BVA Task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_del1 = client_bva.delete(f"/tasks/{task_id}")
    assert r_del1.status_code == 204
    assert r_del1.content == b""

    r_del2 = client_bva.delete(f"/tasks/{task_id}")
    assert r_del2.status_code == 404
    assert "detail" in r_del2.json()

test_delete_same_task_twice_second_returns_404()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app import models

engine_dt = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
DTSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_dt)
models.Base.metadata.create_all(bind=engine_dt)

def override_get_db_dt():
    db = DTSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_dt
client_dt = TestClient(app)

def test_delete_response_body_empty_and_get_detail_contains_id():
    r_create = client_dt.post("/tasks/", json={"title": "DT Task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_del = client_dt.delete(f"/tasks/{task_id}")
    assert r_del.status_code == 204
    assert r_del.content == b""

    r_get = client_dt.get(f"/tasks/{task_id}")
    assert r_get.status_code == 404
    detail = r_get.json()["detail"]
    assert str(task_id) in detail

test_delete_response_body_empty_and_get_detail_contains_id()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app import models

engine_ep = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
EPSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_ep)
models.Base.metadata.create_all(bind=engine_ep)

def override_get_db_ep():
    db = EPSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_ep
client_ep = TestClient(app)

def test_delete_one_task_does_not_affect_others():
    r_a = client_ep.post("/tasks/", json={"title": "Task Alpha", "completed": False})
    assert r_a.status_code == 201
    id_a = r_a.json()["id"]

    r_b = client_ep.post("/tasks/", json={"title": "Task Beta", "completed": True})
    assert r_b.status_code == 201
    id_b = r_b.json()["id"]

    r_del = client_ep.delete(f"/tasks/{id_a}")
    assert r_del.status_code == 204

    r_get_a = client_ep.get(f"/tasks/{id_a}")
    assert r_get_a.status_code == 404

    r_get_b = client_ep.get(f"/tasks/{id_b}")
    assert r_get_b.status_code == 200
    body_b = r_get_b.json()
    assert body_b["id"] == id_b
    assert body_b["title"] == "Task Beta"
    assert body_b["completed"] == True

test_delete_one_task_does_not_affect_others()