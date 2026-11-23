from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# Ensure DB is empty
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

payload = {"title": "Write tests", "description": "Create test suite", "completed": False}
r = client.post("/tasks/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["id"] == 1
assert data["title"] == "Write tests"
assert data["description"] == "Create test suite"
assert data["completed"] is False

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# Ensure DB is empty
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

payload = {"description": "Missing title"}
r = client.post("/tasks/", json=payload)
assert r.status_code == 422
detail = r.json().get("detail", [])
assert any("title" in str(d) for d in detail)

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# Ensure DB is empty
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

max_title = "A" * 100
payload = {"title": max_title, "description": "Max length title", "completed": False}
r = client.post("/tasks/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["id"] == 1
assert data["title"] == max_title
assert data["description"] == "Max length title"
assert data["completed"] is False
