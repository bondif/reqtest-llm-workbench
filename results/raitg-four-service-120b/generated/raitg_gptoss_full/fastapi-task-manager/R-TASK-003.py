from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Valid Task", "description": "A test", "completed": False}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == "Valid Task"
assert isinstance(data["id"], int)
assert data["completed"] is False

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": 123, "description": "Bad", "completed": False}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
err = resp.json()
assert any("title" in e.get("loc", []) for e in err.get("detail", []))

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
title = "a" * 100
payload = {"title": title, "description": "max length", "completed": False}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
assert resp.json()["title"] == title
