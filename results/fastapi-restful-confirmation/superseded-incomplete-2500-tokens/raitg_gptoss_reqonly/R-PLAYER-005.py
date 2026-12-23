from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Create a player
payload = {"name":"Test Player","squadNumber":12345}
resp = client.post("/players", json=payload)
assert resp.status_code == 201
# Retrieve the player
resp = client.get("/players/squadNumber/12345")
assert resp.status_code == 200
data = resp.json()
assert data["squadNumber"] == 12345

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
resp = client.get("/players/squadNumber/999999")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
resp = client.get("/players/squadNumber/0")
assert resp.status_code == 404
