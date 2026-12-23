from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"title": "Test Task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert data.get("completed") is False, f"Expected completed=false, got {data.get('completed')}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"title": "Test Task", "completed": "yes"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 400, f"Expected 400, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"title": "Test Task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
data = response.json()
assert data.get("completed") is False, f"Expected completed=false, got {data.get('completed')}"
