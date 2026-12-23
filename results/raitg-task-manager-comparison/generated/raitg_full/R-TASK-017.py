from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "title": "Test Task",
    "due_date": "2024-12-31",
    "priority": "high"
}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "title": "Test Task",
    "due_date": "2024-12-31",
    "description": 123
}
response = client.post("/tasks/", json=payload)
assert response.status_code >= 400, f"Expected 4xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "title": "Boundary Task",
    "due_date": "2024-12-31"
}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
