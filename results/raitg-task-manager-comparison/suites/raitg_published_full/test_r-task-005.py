from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_ep.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(5):
    r = client.post("/tasks/", json={"title": f"task_{i}", "completed": False})
    assert r.status_code == 201

r = client.get("/tasks/?skip=2&limit=2")
assert r.status_code == 200
data = r.json()
assert len(data) == 2
assert data[0]["title"] == "task_2"
assert data[1]["title"] == "task_3"

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_neg_skip.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

r = client.get("/tasks/?skip=-1&limit=10")
assert r.status_code == 422
body = r.json()
assert "detail" in body

r2 = client.get("/tasks/?skip=0&limit=0")
assert r2.status_code == 422

r3 = client.get("/tasks/?skip=0&limit=1001")
assert r3.status_code == 422

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_bva_skip.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(3):
    r = client.post("/tasks/", json={"title": f"bva_task_{i}", "completed": False})
    assert r.status_code == 201

r_eq = client.get("/tasks/?skip=3&limit=10")
assert r_eq.status_code == 200
assert r_eq.json() == []

r_minus1 = client.get("/tasks/?skip=2&limit=10")
assert r_minus1.status_code == 200
assert len(r_minus1.json()) == 1
assert r_minus1.json()[0]["title"] == "bva_task_2"

r_plus1 = client.get("/tasks/?skip=4&limit=10")
assert r_plus1.status_code == 200
assert r_plus1.json() == []

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_bva_limit.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(5):
    r = client.post("/tasks/", json={"title": f"lim_task_{i}", "completed": False})
    assert r.status_code == 201

r1 = client.get("/tasks/?skip=0&limit=1")
assert r1.status_code == 200
assert len(r1.json()) == 1

r1000 = client.get("/tasks/?skip=0&limit=1000")
assert r1000.status_code == 200
assert len(r1000.json()) == 5

r1001 = client.get("/tasks/?skip=0&limit=1001")
assert r1001.status_code == 422

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_dt.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(10):
    r = client.post("/tasks/", json={"title": f"task_{i}", "completed": False})
    assert r.status_code == 201

r_a = client.get("/tasks/?skip=0&limit=3")
assert r_a.status_code == 200
data_a = r_a.json()
assert len(data_a) == 3
assert [t["title"] for t in data_a] == ["task_0", "task_1", "task_2"]

r_b = client.get("/tasks/?skip=3&limit=3")
assert r_b.status_code == 200
data_b = r_b.json()
assert len(data_b) == 3
assert [t["title"] for t in data_b] == ["task_3", "task_4", "task_5"]

r_c = client.get("/tasks/?skip=7&limit=5")
assert r_c.status_code == 200
data_c = r_c.json()
assert len(data_c) == 3
assert [t["title"] for t in data_c] == ["task_7", "task_8", "task_9"]

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)


from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r005_bva_default.db"
test_engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(3):
    r = client.post("/tasks/", json={"title": f"task_{i}", "completed": False})
    assert r.status_code == 201

r_all = client.get("/tasks/?skip=0&limit=100")
assert r_all.status_code == 200
assert len(r_all.json()) == 3

r_skip1 = client.get("/tasks/?skip=1&limit=100")
assert r_skip1.status_code == 200
data = r_skip1.json()
assert len(data) == 2
assert data[0]["title"] == "task_1"
assert data[1]["title"] == "task_2"

app.dependency_overrides.clear()
Base.metadata.drop_all(bind=test_engine)
