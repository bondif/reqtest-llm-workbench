from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": "Valid Task", "description": "Test description"}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": 123, "description": "Test description"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"title": "", "description": "Test description"}
response = client.post("/tasks/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"
