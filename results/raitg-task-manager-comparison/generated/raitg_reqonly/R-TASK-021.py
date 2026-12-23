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
task = response.json()
assert task["title"] == payload["title"], "Title mismatch"
# GET to confirm persistence
get_response = client.get(f"/tasks/{task['id']}")
assert get_response.status_code == 200, f"GET failed with {get_response.status_code}"
get_task = get_response.json()
assert get_task["id"] == task["id"], "ID mismatch"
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

title = "A" * 255
payload = {
    "title": title,
    "description": "Boundary title length"
}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
task = response.json()
assert len(task["title"]) == 255, "Title length mismatch"
# GET to confirm persistence
get_response = client.get(f"/tasks/{task['id']}")
assert get_response.status_code == 200, f"GET failed with {get_response.status_code}"
