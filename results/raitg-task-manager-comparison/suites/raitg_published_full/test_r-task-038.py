import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_r038_pos.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_put_ignores_body_id_uses_url_id():
    r_create = client.post("/tasks/", json={"title": "Original Title", "completed": False})
    assert r_create.status_code == 201
    real_id = r_create.json()["id"]
    fake_id = real_id + 9999
    r_put = client.put(f"/tasks/{real_id}", json={"id": fake_id, "title": "Updated Title"})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["id"] == real_id
    assert body["id"] != fake_id
    assert body["title"] == "Updated Title"

test_put_ignores_body_id_uses_url_id()
Base.metadata.drop_all(bind=test_engine)
import os; os.remove("./test_r038_pos.db") if os.path.exists("./test_r038_pos.db") else None

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_r038_neg.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_put_body_id_pointing_to_nonexistent_task_still_uses_url_id():
    r_create = client.post("/tasks/", json={"title": "NEG Test Task", "completed": False})
    assert r_create.status_code == 201
    real_id = r_create.json()["id"]
    nonexistent_id = 888888
    r_put = client.put(f"/tasks/{real_id}", json={"id": nonexistent_id, "title": "NEG Updated"})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["id"] == real_id
    assert body["id"] != nonexistent_id
    assert body["title"] == "NEG Updated"

test_put_body_id_pointing_to_nonexistent_task_still_uses_url_id()
Base.metadata.drop_all(bind=test_engine)
import os; os.remove("./test_r038_neg.db") if os.path.exists("./test_r038_neg.db") else None

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_r038_bva.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_put_body_id_equals_url_id_boundary():
    r_create = client.post("/tasks/", json={"title": "BVA Task", "completed": False})
    assert r_create.status_code == 201
    real_id = r_create.json()["id"]
    r_put = client.put(f"/tasks/{real_id}", json={"id": real_id, "title": "BVA Updated"})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["id"] == real_id
    assert body["title"] == "BVA Updated"
    assert body["completed"] == False
    r_get = client.get(f"/tasks/{real_id}")
    assert r_get.status_code == 200
    assert r_get.json()["id"] == real_id
    assert r_get.json()["title"] == "BVA Updated"

test_put_body_id_equals_url_id_boundary()
Base.metadata.drop_all(bind=test_engine)
import os; os.remove("./test_r038_bva.db") if os.path.exists("./test_r038_bva.db") else None

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_r038_dt.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_put_url_nonexistent_id_returns_404_regardless_of_body_id():
    r_create = client.post("/tasks/", json={"title": "DT Task", "completed": False})
    assert r_create.status_code == 201
    real_id = r_create.json()["id"]
    nonexistent_url_id = real_id + 7777
    r_put = client.put(f"/tasks/{nonexistent_url_id}", json={"id": real_id, "title": "Should Not Update"})
    assert r_put.status_code == 404
    r_get = client.get(f"/tasks/{real_id}")
    assert r_get.status_code == 200
    assert r_get.json()["title"] == "DT Task"

test_put_url_nonexistent_id_returns_404_regardless_of_body_id()
Base.metadata.drop_all(bind=test_engine)
import os; os.remove("./test_r038_dt.db") if os.path.exists("./test_r038_dt.db") else None

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_r038_stc.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_put_body_id_does_not_mutate_other_task():
    r_a = client.post("/tasks/", json={"title": "Task A", "completed": False})
    assert r_a.status_code == 201
    id_a = r_a.json()["id"]
    r_b = client.post("/tasks/", json={"title": "Task B", "completed": False})
    assert r_b.status_code == 201
    id_b = r_b.json()["id"]
    assert id_a != id_b
    r_put = client.put(f"/tasks/{id_a}", json={"id": id_b, "title": "Task A Updated"})
    assert r_put.status_code == 200
    body = r_put.json()
    assert body["id"] == id_a
    assert body["title"] == "Task A Updated"
    r_b_check = client.get(f"/tasks/{id_b}")
    assert r_b_check.status_code == 200
    assert r_b_check.json()["title"] == "Task B"
    assert r_b_check.json()["id"] == id_b

test_put_body_id_does_not_mutate_other_task()
Base.metadata.drop_all(bind=test_engine)
import os; os.remove("./test_r038_stc.db") if os.path.exists("./test_r038_stc.db") else None