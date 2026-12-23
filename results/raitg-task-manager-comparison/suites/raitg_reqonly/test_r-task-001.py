from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": "Test Task", "description": "A sample task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert "id" in data, "Response missing 'id'"
assert data["title"] == payload["title"], "Title mismatch"
assert data["completed"] is False, "Completed should be False"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"description": "Missing title"}
response = client.post("/tasks/", json=payload)
assert 400 <= response.status_code < 500, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
max_title = "a" * 255
payload = {"title": max_title, "description": "Boundary title length"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert data["title"] == max_title, "Title mismatch at boundary"
assert data["completed"] is False, "Completed should be False"
