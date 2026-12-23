from app import app
from fastapi.testclient import TestClient

client = TestClient(app)
payload = {"name": "John Doe", "dateOfBirth": "1990-12-31"}
response = client.post("/players/", json=payload)
assert 200 <= response.status_code < 300, f"Expected 2xx, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)
payload = {"name": "Jane Doe", "dateOfBirth": "31-12-1990"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)
payload = {"name": "Bob Smith", "dateOfBirth": "1990-02-30"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
