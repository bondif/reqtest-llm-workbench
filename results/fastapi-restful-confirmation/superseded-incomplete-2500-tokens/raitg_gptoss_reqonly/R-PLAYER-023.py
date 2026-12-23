from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name": "Test Player", "squadNumber": 10}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name": "Test Player", "squadNumber": -5}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name": "Test Player", "squadNumber": 0}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
