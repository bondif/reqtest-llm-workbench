from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_test = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)
Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_idempotent_second_call_returns_404():
    r_create = client.post("/tasks/", json={"title": "idempotent task", "description": "test", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_del1 = client.delete(f"/tasks/{task_id}")
    assert r_del1.status_code == 204
    assert r_del1.content == b""

    r_del2 = client.delete(f"/tasks/{task_id}")
    assert r_del2.status_code == 404
    detail = r_del2.json()["detail"]
    assert str(task_id) in detail

test_delete_idempotent_second_call_returns_404()
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_test2 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal2 = sessionmaker(autocommit=False, autoflush=False, bind=engine_test2)
Base.metadata.create_all(bind=engine_test2)

def override_get_db2():
    db = TestingSessionLocal2()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db2
client2 = TestClient(app)

def test_delete_nonexistent_task_returns_404_immediately():
    r = client2.delete("/tasks/999999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]
    assert r.status_code != 204
    assert r.status_code != 200
    assert r.status_code != 500

test_delete_nonexistent_task_returns_404_immediately()
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_test3 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
TestingSessionLocal3 = sessionmaker(autocommit=False, autoflush=False, bind=engine_test3)
Base.metadata.create_all(bind=engine_test3)

def override_get_db3():
    db = TestingSessionLocal3()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db3
client3 = TestClient(app)

def test_delete_idempotent_resource_truly_gone_get_also_404():
    r_create = client3.post("/tasks/", json={"title": "boundary task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r1 = client3.delete(f"/tasks/{task_id}")
    assert r1.status_code == 204
    assert r1.content == b""

    r2 = client3.delete(f"/tasks/{task_id}")
    assert r2.status_code == 404
    assert str(task_id) in r2.json()["detail"]

    r3 = client3.delete(f"/tasks/{task_id}")
    assert r3.status_code == 404
    assert r3.status_code != 204
    assert r3.status_code != 200
    assert r3.status_code != 500

    r_get = client3.get(f"/tasks/{task_id}")
    assert r_get.status_code == 404
    assert str(task_id) in r_get.json()["detail"]

test_delete_idempotent_resource_truly_gone_get_also_404()
app.dependency_overrides.clear()