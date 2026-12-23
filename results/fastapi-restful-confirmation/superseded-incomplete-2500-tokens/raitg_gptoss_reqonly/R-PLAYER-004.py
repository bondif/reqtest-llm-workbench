from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/10")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert isinstance(data, dict), "Response payload is not a JSON object"
assert data.get("squadNumber") == 10, f"Expected squadNumber 10, got {data.get('squadNumber')}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/-5")
assert response.status_code == 404, f"Expected 404, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get("/players/squadNumber/1")
assert response.status_code == 200, f"Expected 200, got {response.status_code}"
data = response.json()
assert isinstance(data, dict), "Response payload is not a JSON object"
assert data.get("squadNumber") == 1, f"Expected squadNumber 1, got {data.get('squadNumber')}"
