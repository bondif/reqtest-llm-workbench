from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
payload = {"playerId": "unique123", "name": "John Doe"}
response = client.post("/players/", json=payload)
assert response.status_code == 201, f"Expected 201, got {response.status_code}"
assert response.json().get("playerId") == "unique123", "Response payload missing playerId"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Precondition: create player
client.post("/players/", json={"playerId": "player123", "name": "Jane"})
# Action: duplicate
response = client.post("/players/", json={"playerId": "player123", "name": "Jane"})
assert response.status_code == 409, f"Expected 409, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
max_id = "a" * 255
# Precondition: create player with max length ID
client.post("/players/", json={"playerId": max_id, "name": "Boundary"})
# Action: duplicate
response = client.post("/players/", json={"playerId": max_id, "name": "Boundary"})
assert response.status_code == 409, f"Expected 409, got {response.status_code}"
