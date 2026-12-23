from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.post("/players/", json={"id": 123, "name": "John Doe"})
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.post("/players/", json={"id": "abc", "name": "John Doe"})
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.post("/players/", json={"id": "123", "name": "John Doe"})
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
