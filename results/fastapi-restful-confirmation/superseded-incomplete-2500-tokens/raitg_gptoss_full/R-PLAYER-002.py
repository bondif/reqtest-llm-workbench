from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/2")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert data.get("id") == 2, f"Expected id 2, got {data.get('id')}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/0")
assert response.status_code == 404, f"Expected 404, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/1")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert data.get("id") == 1, f"Expected id 1, got {data.get('id')}"
