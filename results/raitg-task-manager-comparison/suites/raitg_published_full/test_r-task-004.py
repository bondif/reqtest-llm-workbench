from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_ep.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

client.post("/tasks/", json={"title": "Task A", "description": "desc a", "completed": False})
client.post("/tasks/", json={"title": "Task B", "description": "desc b", "completed": True})

r = client.get("/tasks/")
assert r.status_code == 200
data = r.json()
assert isinstance(data, list)
assert len(data) == 2
assert data[0]["title"] == "Task A"
assert data[0]["completed"] == False
assert data[1]["title"] == "Task B"
assert data[1]["completed"] == True
assert "id" in data[0]
assert "created_at" in data[0]

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_neg.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

r = client.get("/tasks/?skip=abc")
assert r.status_code == 422
body = r.json()
assert "detail" in body

r2 = client.get("/tasks/?limit=xyz")
assert r2.status_code == 422
assert "detail" in r2.json()

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_bva_skip0.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(3):
    client.post("/tasks/", json={"title": f"T{i}", "completed": False})

r = client.get("/tasks/?skip=0")
assert r.status_code == 200
data = r.json()
assert len(data) == 3
assert data[0]["title"] == "T0"

r_neg = client.get("/tasks/?skip=-1")
assert r_neg.status_code == 422

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_bva_limit1.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(3):
    client.post("/tasks/", json={"title": f"LT{i}", "completed": False})

r = client.get("/tasks/?limit=1")
assert r.status_code == 200
data = r.json()
assert len(data) == 1
assert data[0]["title"] == "LT0"

r0 = client.get("/tasks/?limit=0")
assert r0.status_code == 422

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_bva_skip_eq.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(3):
    client.post("/tasks/", json={"title": f"SK{i}", "completed": False})

r_eq = client.get("/tasks/?skip=3")
assert r_eq.status_code == 200
assert r_eq.json() == []

r_lt = client.get("/tasks/?skip=2")
assert r_lt.status_code == 200
data_lt = r_lt.json()
assert len(data_lt) == 1
assert data_lt[0]["title"] == "SK2"

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_dt_filter.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

client.post("/tasks/", json={"title": "Done1", "completed": True})
client.post("/tasks/", json={"title": "Done2", "completed": True})
client.post("/tasks/", json={"title": "Todo1", "completed": False})
client.post("/tasks/", json={"title": "Todo2", "completed": False})

r_true = client.get("/tasks/?completed=true")
assert r_true.status_code == 200
data_true = r_true.json()
assert len(data_true) == 2
assert all(t["completed"] == True for t in data_true)

r_false = client.get("/tasks/?completed=false")
assert r_false.status_code == 200
data_false = r_false.json()
assert len(data_false) == 2
assert all(t["completed"] == False for t in data_false)

r_all = client.get("/tasks/")
assert r_all.status_code == 200
assert len(r_all.json()) == 4

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_bva_limit_max.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

r_max = client.get("/tasks/?limit=1000")
assert r_max.status_code == 200
assert isinstance(r_max.json(), list)

r_over = client.get("/tasks/?limit=1001")
assert r_over.status_code == 422
body = r_over.json()
assert "detail" in body

r_999 = client.get("/tasks/?limit=999")
assert r_999.status_code == 200
assert isinstance(r_999.json(), list)

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB = "sqlite:///./test_r004_ep_combined.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

for i in range(5):
    client.post("/tasks/", json={"title": f"Item{i}", "completed": False})

r = client.get("/tasks/?skip=2&limit=2")
assert r.status_code == 200
data = r.json()
assert len(data) == 2
assert data[0]["title"] == "Item2"
assert data[1]["title"] == "Item3"

Base.metadata.drop_all(bind=engine)
app.dependency_overrides.clear()