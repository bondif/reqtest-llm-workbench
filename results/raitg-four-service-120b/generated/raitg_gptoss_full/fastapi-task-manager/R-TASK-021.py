from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

title = f"Task {uuid.uuid4()}"
payload = {"title": title, "description": "desc", "completed": False}

r = client.post("/tasks/", json=payload)
assert r.status_code == 201

data = r.json()
assert data["title"] == title
assert data["description"] == "desc"
assert data["completed"] is False

task_id = data["id"]

r2 = client.get(f"/tasks/{task_id}")
assert r2.status_code == 200

data2 = r2.json()
assert data2 == data

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

payload = {"title": "", "description": "no title", "completed": False}

r = client.post("/tasks/", json=payload)
assert r.status_code == 422

r2 = client.get("/tasks/")
assert r2.status_code == 200

tasks = r2.json()
assert all(t["title"] != "" for t in tasks)

from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

ids = []
for i in range(2):
    title = f"BVA-{i}-{uuid.uuid4()}"
    r = client.post("/tasks/", json={"title": title, "description": "", "completed": False})
    assert r.status_code == 201
    ids.append(r.json()["id"])

r1 = client.get("/tasks/", params={"limit": 1})
assert r1.status_code == 200
assert len(r1.json()) == 1

r2 = client.get("/tasks/", params={"skip": 0, "limit": 2})
assert r2.status_code == 200
assert len(r2.json()) >= 1

r3 = client.get("/tasks/", params={"skip": -1})
assert r3.status_code == 422

r4 = client.get("/tasks/", params={"limit": 1000})
assert r4.status_code == 200
assert len(r4.json()) <= 1000
