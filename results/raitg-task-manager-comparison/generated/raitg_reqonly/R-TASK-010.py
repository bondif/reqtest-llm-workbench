from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a task
create_resp = client.post("/tasks", json={"title":"Initial Task","description":"Initial description"})
assert create_resp.status_code == 200
task = create_resp.json()
task_id = task["id"]

# Update the task
update_body = {"title":"Updated Task","description":"Updated description"}
update_resp = client.put(f"/tasks/{task_id}", json=update_body)
assert update_resp.status_code == 200
updated_task = update_resp.json()
assert updated_task["title"] == "Updated Task"
assert updated_task["description"] == "Updated description"

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a task
create_resp = client.post("/tasks", json={"title":"Task for negative","description":"Desc"})
assert create_resp.status_code == 200
task_id = create_resp.json()["id"]

# Attempt to update with invalid body (missing title)
invalid_body = {"description":"No title"}
update_resp = client.put(f"/tasks/{task_id}", json=invalid_body)
assert 400 <= update_resp.status_code < 500

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a task
create_resp = client.post("/tasks", json={"title":"Boundary Task","description":"Desc"})
assert create_resp.status_code == 200
task_id = create_resp.json()["id"]

# Update title to maximum length (255 chars)
max_title = "a" * 255
update_body = {"title": max_title, "description":"Desc"}
update_resp = client.put(f"/tasks/{task_id}", json=update_body)
assert update_resp.status_code == 200
updated_task = update_resp.json()
assert len(updated_task["title"]) == 255
