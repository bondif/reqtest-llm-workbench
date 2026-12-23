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

def test_delete_all_tasks_leaves_empty_list():
    for i in range(3):
        r = client.post("/tasks/", json={"title": f"Task {i}", "completed": False})
        assert r.status_code == 201
    r = client.get("/tasks/")
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 3
    for task in tasks:
        rd = client.delete(f"/tasks/{task['id']}")
        assert rd.status_code == 204
    r_final = client.get("/tasks/")
    assert r_final.status_code == 200
    assert r_final.json() == []

test_delete_all_tasks_leaves_empty_list()
app.dependency_overrides.clear()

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

def test_delete_nonexistent_task_returns_404():
    r = client2.delete("/tasks/99999")
    assert r.status_code == 404
    body = r.json()
    assert "detail" in body
    assert "99999" in body["detail"]

test_delete_nonexistent_task_returns_404()
app.dependency_overrides.clear()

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

def test_delete_single_task_leaves_empty_list():
    r = client3.post("/tasks/", json={"title": "Only Task", "completed": False})
    assert r.status_code == 201
    task_id = r.json()["id"]
    r_list = client3.get("/tasks/")
    assert r_list.status_code == 200
    assert len(r_list.json()) == 1
    rd = client3.delete(f"/tasks/{task_id}")
    assert rd.status_code == 204
    r_empty = client3.get("/tasks/")
    assert r_empty.status_code == 200
    assert r_empty.json() == []
    assert len(r_empty.json()) == 0

test_delete_single_task_leaves_empty_list()
app.dependency_overrides.clear()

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

def test_delete_task_state_transition_not_retrievable():
    r = client4.post("/tasks/", json={"title": "State Task", "completed": False})
    assert r.status_code == 201
    tid = r.json()["id"]
    r_get = client4.get(f"/tasks/{tid}")
    assert r_get.status_code == 200
    assert r_get.json()["id"] == tid
    rd = client4.delete(f"/tasks/{tid}")
    assert rd.status_code == 204
    r_gone = client4.get(f"/tasks/{tid}")
    assert r_gone.status_code == 404
    r_list = client4.get("/tasks/")
    assert r_list.status_code == 200
    assert r_list.json() == []

test_delete_task_state_transition_not_retrievable()
app.dependency_overrides.clear()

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

def test_delete_already_deleted_task_returns_404():
    r = client5.post("/tasks/", json={"title": "Double Delete", "completed": False})
    assert r.status_code == 201
    tid = r.json()["id"]
    rd1 = client5.delete(f"/tasks/{tid}")
    assert rd1.status_code == 204
    rd2 = client5.delete(f"/tasks/{tid}")
    assert rd2.status_code == 404
    body = rd2.json()
    assert "detail" in body
    r_list = client5.get("/tasks/")
    assert r_list.status_code == 200
    assert r_list.json() == []

test_delete_already_deleted_task_returns_404()
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_mem6 = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionMem6 = sessionmaker(autocommit=False, autoflush=False, bind=engine_mem6)
Base.metadata.create_all(bind=engine_mem6)

def override_get_db6():
    db = SessionMem6()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db6
client6 = TestClient(app)

def test_delete_all_tasks_partial_then_complete():
    r1 = client6.post("/tasks/", json={"title": "Task A", "completed": False})
    assert r1.status_code == 201
    id1 = r1.json()["id"]
    r2 = client6.post("/tasks/", json={"title": "Task B", "completed": True})
    assert r2.status_code == 201
    id2 = r2.json()["id"]
    rd1 = client6.delete(f"/tasks/{id1}")
    assert rd1.status_code == 204
    r_mid = client6.get("/tasks/")
    assert r_mid.status_code == 200
    mid_list = r_mid.json()
    assert len(mid_list) == 1
    assert mid_list[0]["id"] == id2
    rd2 = client6.delete(f"/tasks/{id2}")
    assert rd2.status_code == 204
    r_final = client6.get("/tasks/")
    assert r_final.status_code == 200
    assert r_final.json() == []
    assert len(r_final.json()) == 0

test_delete_all_tasks_partial_then_complete()
app.dependency_overrides.clear()