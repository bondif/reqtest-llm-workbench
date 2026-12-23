from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

response = client.get("/tasks/999999")
assert response.status_code == 404, f"Expected 404, got {response.status_code}"
assert response.json().get("detail") == "Task not found", f"Unexpected detail: {response.json()}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a new task
create_resp = client.post("/tasks", json={"title":"Sample Task","description":"Sample"})
assert create_resp.status_code == 201, f"Task creation failed: {create_resp.status_code}"
task_id = create_resp.json().get("id")
assert task_id is not None, "No task ID returned"

# Retrieve the created task
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}"
assert "title" in get_resp.json(), "Task data missing title"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

response = client.get("/tasks/0")
assert response.status_code == 404, f"Expected 404, got {response.status_code}"
assert response.json().get("detail") == "Task not found", f"Unexpected detail: {response.json()}"
