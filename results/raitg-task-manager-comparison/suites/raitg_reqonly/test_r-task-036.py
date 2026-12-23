from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Ensure at least one completed task exists
resp = client.post("/tasks", json={"title":"Test Task","completed":True})
assert resp.status_code == 201

# Fetch completed tasks
resp = client.get("/tasks?completed=true")
assert resp.status_code == 200
tasks = resp.json()
assert isinstance(tasks, list)
assert len(tasks) > 0
for t in tasks:
    assert t.get("completed") is True


from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

resp = client.get("/tasks?completed=invalid")
assert resp.status_code == 400


from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a non-completed task
resp = client.post("/tasks", json={"title":"NonCompleted","completed":False})
assert resp.status_code == 201

# Fetch completed tasks
resp = client.get("/tasks?completed=true")
assert resp.status_code == 200
tasks = resp.json()
assert isinstance(tasks, list)
assert len(tasks) == 0
