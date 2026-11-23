from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

# create a unique task
title = f"Task {uuid.uuid4()}"
resp = client.post("/tasks/", json={"title": title, "description": "desc", "completed": False})
assert resp.status_code == 201
task_id = resp.json()["id"]

# request with skip=1 should skip the only task
r = client.get("/tasks/?skip=1")
assert r.status_code == 200
assert r.json() == []  # no tasks returned

from fastapi.testclient import TestClient
from app.main import app
import uuid

client = TestClient(app)

title = f"Task {uuid.uuid4()}"
resp = client.post("/tasks/", json={"title": title, "description": "desc", "completed": False})
assert resp.status_code == 201
created = resp.json()
assert "id" in created

r = client.get("/tasks/?skip=0")
assert r.status_code == 200
tasks = r.json()
assert any(t["id"] == created["id"] and t["title"] == title for t in tasks)

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

r = client.get("/tasks/?skip=-1")
assert r.status_code == 422
detail = r.json().get("detail")
assert isinstance(detail, list)
assert any("skip" in str(d) and "greater than or equal to 0" in str(d) for d in detail)
