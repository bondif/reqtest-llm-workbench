from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create 3 tasks
ids = []
for i in range(3):
    response = client.post("/tasks", json={"title": f"Task {i}"})
    assert response.status_code == 201
    ids.append(response.json()["id"])

# Delete each task
for task_id in ids:
    del_resp = client.delete(f"/tasks/{task_id}")
    assert del_resp.status_code == 200

# Get tasks
get_resp = client.get("/tasks")
assert get_resp.status_code == 200
assert get_resp.json() == []

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Attempt to delete a non-existent task
del_resp = client.delete("/tasks/9999")
assert del_resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a single task
create_resp = client.post("/tasks", json={"title": "Single Task"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

# Delete the task
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 200

# Get tasks
get_resp = client.get("/tasks")
assert get_resp.status_code == 200
assert get_resp.json() == []
