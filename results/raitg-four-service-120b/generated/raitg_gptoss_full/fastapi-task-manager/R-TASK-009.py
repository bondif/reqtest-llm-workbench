from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Create a new task
payload = {"title": "Sample Task", "description": "Sample description", "completed": False}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["title"] == payload["title"]
assert created["description"] == payload["description"]
assert created["completed"] == payload["completed"]
assert isinstance(created["id"], int)
assert isinstance(created["created_at"], str)
assert created["updated_at"] is None

# Retrieve the same task
task_id = created["id"]
resp = client.get(f"/tasks/{task_id}")
assert resp.status_code == 200
retrieved = resp.json()
assert retrieved == {
    "id": task_id,
    "title": payload["title"],
    "description": payload["description"],
    "completed": payload["completed"],
    "created_at": created["created_at"],
    "updated_at": None
}


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

unknown_id = 123456
resp = client.get(f"/tasks/{unknown_id}")
assert resp.status_code == 404
assert resp.json() == {"detail": f"Task with id {unknown_id} not found"}


from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

boundary_id = 0
resp = client.get(f"/tasks/{boundary_id}")
assert resp.status_code == 404
assert resp.json() == {"detail": f"Task with id {boundary_id} not found"}
