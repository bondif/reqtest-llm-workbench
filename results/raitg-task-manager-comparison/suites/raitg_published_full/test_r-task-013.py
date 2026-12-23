from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_pos.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_existing_task_returns_204():
    r_create = client.post("/tasks/", json={"title": "Task to delete", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_delete = client.delete(f"/tasks/{task_id}")
    assert r_delete.status_code == 204
    assert r_delete.content == b""

    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 404

test_delete_existing_task_returns_204()
app.dependency_overrides.clear()
import os; os.remove("./test_del_pos.db") if os.path.exists("./test_del_pos.db") else None

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_neg.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_nonexistent_task_returns_404():
    r = client.delete("/tasks/999999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "999999" in body["detail"]

test_delete_nonexistent_task_returns_404()
app.dependency_overrides.clear()
import os; os.remove("./test_del_neg.db") if os.path.exists("./test_del_neg.db") else None

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_bva.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_task_id_boundary_one():
    r_create = client.post("/tasks/", json={"title": "Boundary task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    assert task_id == 1

    r_delete = client.delete("/tasks/1")
    assert r_delete.status_code == 204
    assert r_delete.content == b""

    r_get = client.get("/tasks/1")
    assert r_get.status_code == 404

test_delete_task_id_boundary_one()
app.dependency_overrides.clear()
import os; os.remove("./test_del_bva.db") if os.path.exists("./test_del_bva.db") else None

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_stc.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_task_twice_second_returns_404():
    r_create = client.post("/tasks/", json={"title": "Double delete task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_first = client.delete(f"/tasks/{task_id}")
    assert r_first.status_code == 204
    assert r_first.content == b""

    r_second = client.delete(f"/tasks/{task_id}")
    assert r_second.status_code == 404
    body = r_second.json()
    assert "detail" in body
    assert str(task_id) in body["detail"]

test_delete_task_twice_second_returns_404()
app.dependency_overrides.clear()
import os; os.remove("./test_del_stc.db") if os.path.exists("./test_del_stc.db") else None

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_dt.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_task_with_invalid_string_id_returns_422():
    r = client.delete("/tasks/abc")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1

test_delete_task_with_invalid_string_id_returns_422()
app.dependency_overrides.clear()
import os; os.remove("./test_del_dt.db") if os.path.exists("./test_del_dt.db") else None

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_t = create_engine("sqlite:///./test_del_body.db", connect_args={"check_same_thread": False})
SessionLocal_t = sessionmaker(autocommit=False, autoflush=False, bind=engine_t)
Base.metadata.create_all(bind=engine_t)

def override_get_db():
    db = SessionLocal_t()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_delete_task_response_body_is_empty_not_ok_true():
    r_create = client.post("/tasks/", json={"title": "Body check task", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]

    r_delete = client.delete(f"/tasks/{task_id}")
    assert r_delete.status_code == 204
    assert r_delete.content == b""
    content_length = r_delete.headers.get("content-length", "0")
    assert content_length in ("0", None, "")

test_delete_task_response_body_is_empty_not_ok_true()
app.dependency_overrides.clear()
import os; os.remove("./test_del_body.db") if os.path.exists("./test_del_body.db") else None