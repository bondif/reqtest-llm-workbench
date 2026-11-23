from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_test = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)
Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = SessionTest()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_task_creation_persists_positive():
    payload = {"title": "Buy groceries", "description": "Milk and eggs", "completed": False}
    r_post = client.post("/tasks/", json=payload)
    assert r_post.status_code == 201
    body = r_post.json()
    assert body["title"] == "Buy groceries"
    assert body["description"] == "Milk and eggs"
    assert body["completed"] == False
    assert isinstance(body["id"], int)
    assert body["created_at"] is not None
    task_id = body["id"]
    r_get = client.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    assert get_body["id"] == task_id
    assert get_body["title"] == "Buy groceries"
    assert get_body["description"] == "Milk and eggs"
    assert get_body["completed"] == False


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_neg = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionNeg = sessionmaker(autocommit=False, autoflush=False, bind=engine_neg)
Base.metadata.create_all(bind=engine_neg)

def override_get_db_neg():
    db = SessionNeg()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_neg
client_neg = TestClient(app)

def test_task_creation_missing_title_returns_422():
    r = client_neg.post("/tasks/", json={"description": "No title here", "completed": False})
    assert r.status_code == 422
    body = r.json()
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_bva = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionBVA = sessionmaker(autocommit=False, autoflush=False, bind=engine_bva)
Base.metadata.create_all(bind=engine_bva)

def override_get_db_bva():
    db = SessionBVA()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_bva
client_bva = TestClient(app)

def test_task_creation_boundary_title_length():
    r1 = client_bva.post("/tasks/", json={"title": "A", "completed": False})
    assert r1.status_code == 201
    assert r1.json()["title"] == "A"
    title_100 = "B" * 100
    r2 = client_bva.post("/tasks/", json={"title": title_100, "completed": False})
    assert r2.status_code == 201
    assert r2.json()["title"] == title_100
    assert len(r2.json()["title"]) == 100
    r3 = client_bva.post("/tasks/", json={"title": "", "completed": False})
    assert r3.status_code == 422
    title_101 = "C" * 101
    r4 = client_bva.post("/tasks/", json={"title": title_101, "completed": False})
    assert r4.status_code == 422


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_dt = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionDT = sessionmaker(autocommit=False, autoflush=False, bind=engine_dt)
Base.metadata.create_all(bind=engine_dt)

def override_get_db_dt():
    db = SessionDT()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_dt
client_dt = TestClient(app)

def test_task_creation_completed_true_persists():
    r = client_dt.post("/tasks/", json={"title": "Done task", "completed": True})
    assert r.status_code == 201
    body = r.json()
    assert body["completed"] == True
    task_id = body["id"]
    r2 = client_dt.get(f"/tasks/{task_id}")
    assert r2.status_code == 200
    assert r2.json()["completed"] == True
    r3 = client_dt.get("/tasks/?completed=true")
    assert r3.status_code == 200
    ids_true = [t["id"] for t in r3.json()]
    assert task_id in ids_true
    r4 = client_dt.get("/tasks/?completed=false")
    assert r4.status_code == 200
    ids_false = [t["id"] for t in r4.json()]
    assert task_id not in ids_false


from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base

engine_stc = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
SessionSTC = sessionmaker(autocommit=False, autoflush=False, bind=engine_stc)
Base.metadata.create_all(bind=engine_stc)

def override_get_db_stc():
    db = SessionSTC()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db_stc
client_stc = TestClient(app)

def test_task_state_transition_nonexistent_to_persisted():
    r_pre = client_stc.get("/tasks/9999")
    assert r_pre.status_code == 404
    r_post = client_stc.post("/tasks/", json={"title": "State task", "description": "STC test", "completed": False})
    assert r_post.status_code == 201
    body = r_post.json()
    task_id = body["id"]
    assert body["title"] == "State task"
    assert body["description"] == "STC test"
    assert body["completed"] == False
    r_get = client_stc.get(f"/tasks/{task_id}")
    assert r_get.status_code == 200
    get_body = r_get.json()
    assert get_body["id"] == task_id
    assert get_body["title"] == "State task"
    r_list = client_stc.get("/tasks/")
    assert r_list.status_code == 200
    ids = [t["id"] for t in r_list.json()]
    assert task_id in ids
