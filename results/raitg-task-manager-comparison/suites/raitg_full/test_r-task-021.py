from fastapi.testclient import TestClient
from app import app
import uuid

client = TestClient(app)

payload = {
    "title": f"Test Task {uuid.uuid4()}",
    "description": "A test task."
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
created_task = response.json()
assert created_task["title"] == payload["title"], "Title mismatch"

# Verify persistence via GET
get_response = client.get(f"/tasks/{created_task['id']}")
assert get_response.status_code == 200, f"GET failed with {get_response.status_code}"
get_task = get_response.json()
assert get_task["id"] == created_task["id"], "ID mismatch"
assert get_task["title"] == payload["title"], "Title mismatch on GET"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "description": "Missing title"
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 400, f"Expected 400, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
import uuid

client = TestClient(app)

max_title = "A" * 255
payload = {
    "title": max_title,
    "description": "Boundary title length"
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
created_task = response.json()
assert len(created_task["title"]) == 255, "Title length mismatch"

# Verify persistence via GET
get_response = client.get(f"/tasks/{created_task['id']}")
assert get_response.status_code == 200, f"GET failed with {get_response.status_code}"
