import json
from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

def _clean_db():
    db = SessionLocal()
    db.query(models.Task).delete()
    db.commit()
    db.close()

_clean_db()
payload1 = {"title": "Task One", "description": "first", "completed": False}
response1 = client.post("/tasks/", json=payload1)
assert response1.status_code == 201
id1 = response1.json()["id"]
payload2 = {"title": "Task Two", "description": "second", "completed": False}
response2 = client.post("/tasks/", json=payload2)
assert response2.status_code == 201
id2 = response2.json()["id"]
assert id2 > id1
assert id2 == id1 + 1

import json
from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

def _clean_db():
    db = SessionLocal()
    db.query(models.Task).delete()
    db.commit()
    db.close()

_clean_db()
payload = {"description": "no title", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
errors = response.json().get("detail", [])
assert any('title' in err.get('loc', []) for err in errors)
# Verify no task was created
db = SessionLocal()
count = db.query(models.Task).count()
db.close()
assert count == 0

import json
from fastapi.testclient import TestClient
from app.main import app
from app import models
from app.database import SessionLocal

client = TestClient(app)

def _clean_db():
    db = SessionLocal()
    db.query(models.Task).delete()
    db.commit()
    db.close()

_clean_db()
payload = {"title": "Boundary", "description": "first", "completed": False}
resp1 = client.post("/tasks/", json=payload)
assert resp1.status_code == 201
id1 = resp1.json()["id"]
resp2 = client.post("/tasks/", json=payload)
assert resp2.status_code == 201
id2 = resp2.json()["id"]
assert id2 == id1 + 1
assert id2 > id1
