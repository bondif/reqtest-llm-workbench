from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Alice Smith", "dateOfBirth": "1990-05-15"}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Bob Jones", "dateOfBirth": "15-05-1990"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"name": "Charlie Brown", "dateOfBirth": "2023-13-01"}
response = client.post("/players/", json=payload)
assert response.status_code == 422, f"Expected 422, got {response.status_code}"
