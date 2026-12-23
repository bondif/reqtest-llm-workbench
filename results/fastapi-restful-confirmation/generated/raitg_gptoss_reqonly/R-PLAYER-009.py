from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {
    "name": "John Doe",
    "team": "Sharks",
    "age": 25,
    "position": "Forward"
}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {
    "team": "Sharks",
    "age": 25,
    "position": "Forward"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {
    "name": "Jane Smith",
    "team": "Tigers",
    "age": 0,
    "position": "Goalkeeper"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
