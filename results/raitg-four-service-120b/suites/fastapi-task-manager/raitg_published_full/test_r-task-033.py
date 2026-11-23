from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem)
Base.metadata.create_all(bind=engine_mem)

def override_get_db():
    db = SessionMem()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_list_tasks_empty_db_returns_200_and_empty_array():
    r = client.get("/tasks/")
    assert r.status_code == 200
    assert r.json() == []
    assert "application/json" in r.headers["content-type"]


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem2 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem2 = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem2)
Base.metadata.create_all(bind=engine_mem2)

def override_get_db2():
    db = SessionMem2()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db2
client2 = TestClient(app)

def test_list_tasks_invalid_skip_returns_422():
    r = client2.get("/tasks/?skip=-1")
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem3 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem3 = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem3)
Base.metadata.create_all(bind=engine_mem3)

def override_get_db3():
    db = SessionMem3()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db3
client3 = TestClient(app)

def test_list_tasks_boundary_limit_one_empty_db():
    r_valid = client3.get("/tasks/?skip=0&limit=1")
    assert r_valid.status_code == 200
    assert r_valid.json() == []
    r_invalid = client3.get("/tasks/?skip=0&limit=0")
    assert r_invalid.status_code == 422


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem4 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem4 = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem4)
Base.metadata.create_all(bind=engine_mem4)

def override_get_db4():
    db = SessionMem4()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db4
client4 = TestClient(app)

def test_list_tasks_after_create_and_delete_returns_empty_array():
    r_create = client4.post("/tasks/", json={"title": "tmp", "completed": False})
    assert r_create.status_code == 201
    task_id = r_create.json()["id"]
    r_delete = client4.delete(f"/tasks/{task_id}")
    assert r_delete.status_code == 204
    r_list = client4.get("/tasks/")
    assert r_list.status_code == 200
    assert r_list.json() == []


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem5 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem5 = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem5)
Base.metadata.create_all(bind=engine_mem5)

def override_get_db5():
    db = SessionMem5()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db5
client5 = TestClient(app)

def test_list_tasks_boundary_skip_zero_exact_status_and_body():
    r0 = client5.get("/tasks/?skip=0")
    assert r0.status_code == 200
    assert r0.json() == []
    assert "application/json" in r0.headers["content-type"]
    r1 = client5.get("/tasks/?skip=1")
    assert r1.status_code == 200
    assert r1.json() == []
    assert "application/json" in r1.headers["content-type"]
