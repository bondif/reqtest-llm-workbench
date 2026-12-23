from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Create a new task
resp = client.post("/tasks", json={"title":"Test Task","description":"Test"})
assert resp.status_code == 201
task_id = resp.json()["id"]
# Delete the task
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 200
assert del_resp.json()["id"] == task_id


from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Create a new task
resp = client.post("/tasks", json={"title":"Boundary Task","description":"Boundary"})
assert resp.status_code == 201
task_id = resp.json()["id"]
# First DELETE
first = client.delete(f"/tasks/{task_id}")
assert first.status_code == 200
# Second DELETE
second = client.delete(f"/tasks/{task_id}")
assert second.status_code == 404


from fastapi.testclient import TestClient
from app import app
import uuid
client = TestClient(app)
# Generate a random UUID that is unlikely to exist
nonexistent_id = str(uuid.uuid4())
resp = client.delete(f"/tasks/{nonexistent_id}")
assert resp.status_code == 404
