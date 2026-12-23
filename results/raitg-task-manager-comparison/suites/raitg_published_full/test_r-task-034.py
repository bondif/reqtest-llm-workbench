from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r1 = client.post('/tasks/', json={'title': 'Task A', 'completed': False})
assert r1.status_code == 201
r2 = client.post('/tasks/', json={'title': 'Task B', 'completed': False})
assert r2.status_code == 201

id1 = r1.json()['id']
id2 = r2.json()['id']
assert isinstance(id1, int)
assert isinstance(id2, int)
assert id2 > id1
assert id2 == id1 + 1

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

ids = []
for i in range(3):
    r = client.post('/tasks/', json={'title': f'Task {i}', 'completed': False})
    assert r.status_code == 201
    ids.append(r.json()['id'])

assert ids[0] < ids[1]
assert ids[1] < ids[2]
assert ids[1] == ids[0] + 1
assert ids[2] == ids[1] + 1
assert ids[2] == ids[0] + 2

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r = client.post('/tasks/', json={})
assert r.status_code == 422
assert r.status_code != 200
assert r.status_code != 201

body = r.json()
assert 'id' not in body

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r = client.post('/tasks/', json={'title': 'First Task', 'completed': False})
assert r.status_code == 201

body = r.json()
assert isinstance(body['id'], int)
assert body['id'] >= 1
assert body['id'] != 0
assert body['id'] > 0

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r1 = client.post('/tasks/', json={'title': 'Alpha', 'completed': False})
r2 = client.post('/tasks/', json={'title': 'Beta', 'completed': False})
assert r1.status_code == 201
assert r2.status_code == 201

id1 = r1.json()['id']
id2 = r2.json()['id']
diff = id2 - id1
assert diff == 1
assert diff != 0
assert diff > 0
assert id2 != id1

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r = client.post('/tasks/', json={'title': '', 'completed': False})
assert r.status_code == 422
assert r.status_code != 201
assert r.status_code != 200

body = r.json()
assert 'id' not in body

app.dependency_overrides.clear()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

engine_t = create_engine('sqlite://', connect_args={'check_same_thread': False})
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

r1 = client.post('/tasks/', json={'title': 'Valid One', 'completed': False})
assert r1.status_code == 201
id1 = r1.json()['id']
assert isinstance(id1, int)

bad = client.post('/tasks/', json={})
assert bad.status_code == 422

r2 = client.post('/tasks/', json={'title': 'Valid Two', 'completed': False})
assert r2.status_code == 201
id2 = r2.json()['id']
assert isinstance(id2, int)
assert id2 > id1
assert id2 == id1 + 1

app.dependency_overrides.clear()