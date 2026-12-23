from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": "Test Task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert "id" in data, "Response missing 'id'"
assert data["title"] == payload["title"], f"Expected title {payload['title']}, got {data['title']}"
assert data.get("completed") is False, f"Expected completed False, got {data.get('completed')}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {}
response = client.post("/tasks/", json=payload)
assert response.status_code == 400, f"Expected 400, got {response.status_code}"
data = response.json()
assert "detail" in data, "Expected error detail"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
max_title = "a" * 255
payload = {"title": max_title}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert "id" in data, "Response missing 'id'"
assert data["title"] == max_title, f"Expected title length 255, got {len(data['title'])}"
assert data.get("completed") is False, f"Expected completed False, got {data.get('completed')}"
