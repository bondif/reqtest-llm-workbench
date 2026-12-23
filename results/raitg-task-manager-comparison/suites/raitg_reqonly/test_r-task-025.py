from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Precondition: create a task
payload = {"title": "Test Task", "description": "Test"}
create_resp = client.post("/tasks", json=payload)
assert create_resp.status_code in (200, 201)
created_task = create_resp.json()
assert "id" in created_task
# Action: GET /tasks
resp = client.get("/tasks")
assert resp.status_code == 200
assert resp.headers["content-type"] == "application/json"
body = resp.json()
assert isinstance(body, list)
assert any(t["id"] == created_task["id"] for t in body)
# Cleanup: delete the created task
client.delete(f"/tasks/{created_task['id']}")

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Action: POST /tasks with missing title
payload = {"description": "Missing title"}
resp = client.post("/tasks", json=payload)
assert resp.status_code == 400
assert resp.headers["content-type"] == "application/json"
assert "error" in resp.json()


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Precondition: delete all tasks
existing = client.get("/tasks").json()
for t in existing:
    client.delete(f"/tasks/{t['id']}")
# Action: GET /tasks
resp = client.get("/tasks")
assert resp.status_code == 200
assert resp.headers["content-type"] == "application/json"
assert resp.json() == []
