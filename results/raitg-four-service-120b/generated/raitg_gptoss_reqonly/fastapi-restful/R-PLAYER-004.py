from main import app
from fastapi.testclient import TestClient

client = TestClient(app)
# Create a player with a known squadNumber
payload = {"name": "John Doe", "squadNumber": 10, "position": "Forward"}
resp = client.post("/players", json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["squadNumber"] == 10
# Retrieve the same player by squadNumber
resp = client.get(f"/players/squadNumber/{created['squadNumber']}")
assert resp.status_code == 200
assert resp.json() == created

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)
resp = client.get("/players/squadNumber/999")
assert resp.status_code == 404
assert resp.json() == {"detail": "Player not found"}

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)
# Create player with the minimum valid squadNumber
payload = {"name": "Alice Smith", "squadNumber": 1, "position": "Goalkeeper"}
resp = client.post("/players", json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["squadNumber"] == 1
# Retrieve the player using the boundary value
resp = client.get(f"/players/squadNumber/{created['squadNumber']}")
assert resp.status_code == 200
assert resp.json() == created
