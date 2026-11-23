from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a task with all fields set
create_resp = client.post("/tasks/", json={"title": "Original", "description": "Desc", "completed": False})
assert create_resp.status_code == 201
orig = create_resp.json()
task_id = orig["id"]
orig_desc = orig["description"]
orig_completed = orig["completed"]

# Partial update: only change the title
update_resp = client.put(f"/tasks/{task_id}", json={"title": "Updated"})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["title"] == "Updated"
assert updated["description"] == orig_desc
assert updated["completed"] == orig_completed

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Attempt to update a task that does not exist
resp = client.put("/tasks/99999", json={"title": "X"})
assert resp.status_code == 404
body = resp.json()
assert body["detail"] == "Task with id 99999 not found"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a task
create_resp = client.post("/tasks/", json={"title": "Boundary", "description": "Bdesc", "completed": True})
assert create_resp.status_code == 201
orig = create_resp.json()
task_id = orig["id"]
assert orig["updated_at"] is None

# Empty payload update (no fields provided)
empty_resp = client.put(f"/tasks/{task_id}", json={})
assert empty_resp.status_code == 200
updated = empty_resp.json()
assert updated["title"] == "Boundary"
assert updated["description"] == "Bdesc"
assert updated["completed"] is True
assert updated["updated_at"] is None
