from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name": "John Doe", "age": 30}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"age": 25}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name": "A"*51, "age": 25}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
