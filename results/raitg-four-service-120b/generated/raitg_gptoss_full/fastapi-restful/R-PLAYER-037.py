from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Create a player with a known squad number
payload = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 10,
    "position": "Midfielder"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201

# Retrieve the player by squad number
resp = client.get("/players/squadnumber/10")
assert resp.status_code == 200
data = resp.json()
assert data["squadNumber"] == 10
assert data["firstName"] == "Alice"
assert data["lastName"] == "Smith"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

resp = client.get("/players/squadnumber/abc")
assert resp.status_code == 422

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

max_int = 2147483647
resp = client.get(f"/players/squadnumber/{max_int}")
assert resp.status_code == 404
