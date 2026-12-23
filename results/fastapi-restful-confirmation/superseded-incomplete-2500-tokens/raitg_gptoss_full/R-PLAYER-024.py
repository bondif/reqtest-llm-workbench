from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name":"John Doe","dateOfBirth":"1990-01-01"}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name":"Jane Doe","dateOfBirth":"01-01-1990"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"name":"Bob Smith","dateOfBirth":"2023-02-30"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
