from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# Create a task
payload = {"title": "Idempotent Test", "description": "first", "completed": false}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
task_id = resp.json()["id"]
# First delete – should succeed
resp1 = client.delete(f"/tasks/{task_id}")
assert resp1.status_code == 204
assert resp1.content == b""
# Second delete – should be idempotent 404
resp2 = client.delete(f"/tasks/{task_id}")
assert resp2.status_code == 404
assert resp2.json()["detail"] == f"Task with id {task_id} not found"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
nonexistent_id = 99999
resp = client.delete(f"/tasks/{nonexistent_id}")
assert resp.status_code == 404
assert resp.json()["detail"] == f"Task with id {nonexistent_id} not found"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
boundary_id = -1
resp = client.delete(f"/tasks/{boundary_id}")
assert resp.status_code == 404
assert resp.json()["detail"] == f"Task with id {boundary_id} not found"
