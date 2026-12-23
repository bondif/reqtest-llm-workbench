from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

resp1 = client.post("/tasks/", json={"title": "Task 1", "description": "First task"})
assert resp1.status_code == 200
id1 = resp1.json()["id"]

resp2 = client.post("/tasks/", json={"title": "Task 2", "description": "Second task"})
assert resp2.status_code == 200
id2 = resp2.json()["id"]

assert id1 < id2

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

resp = client.post("/tasks/", json={"description": "No title"})
assert resp.status_code == 400

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

resp = client.post("/tasks/", json={"title": "Boundary task", "description": "First task"})
assert resp.status_code == 200
assert resp.json()["id"] == 1
