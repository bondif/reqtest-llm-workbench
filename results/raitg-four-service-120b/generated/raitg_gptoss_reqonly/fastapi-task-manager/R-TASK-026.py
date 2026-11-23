from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Create a task to have a valid id
create_resp = client.post("/tasks", json={"title": "alpha"})
assert create_resp.status_code == 201
task = create_resp.json()
task_id = task["id"]

# Perform supported GET
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 200
payload = get_resp.json()
assert payload["id"] == task_id
assert payload["title"] == "alpha"
assert payload.get("completed") is False

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Create a task to obtain a valid id
create_resp = client.post("/tasks", json={"title": "beta"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

# Attempt unsupported POST on the item endpoint
resp = client.post(f"/tasks/{task_id}")
assert resp.status_code == 405

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Create a task to have a concrete endpoint
create_resp = client.post("/tasks", json={"title": "gamma"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]

# OPTIONS is a boundary method: often allowed even when others are not
opt_resp = client.options(f"/tasks/{task_id}")
assert opt_resp.status_code == 200
allow_header = opt_resp.headers.get("allow", "")
assert "GET" in allow_header
