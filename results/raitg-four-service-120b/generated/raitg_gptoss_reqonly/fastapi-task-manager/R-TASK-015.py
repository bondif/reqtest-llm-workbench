from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# create a task in known state
create_resp = client.post("/tasks", json={"title": "T1", "completed": False})
assert create_resp.status_code == 201
task = create_resp.json()
task_id = task["id"]
assert task["completed"] is False

# update completed to true
update_resp = client.put(f"/tasks/{task_id}", json={"completed": True})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["id"] == task_id
assert updated["completed"] is True
assert updated["title"] == "T1"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

nonexistent_id = 999999
resp = client.put(f"/tasks/{nonexistent_id}", json={"completed": True})
assert resp.status_code == 404
error_body = resp.json()
assert isinstance(error_body, dict)
assert "detail" in error_body

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# create task initially completed true
create_resp = client.post("/tasks", json={"title": "BVA", "completed": True})
assert create_resp.status_code == 201
task = create_resp.json()
task_id = task["id"]
assert task["completed"] is True

# set completed to false (boundary)
update_resp = client.put(f"/tasks/{task_id}", json={"completed": False})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["completed"] is False
assert updated["id"] == task_id
