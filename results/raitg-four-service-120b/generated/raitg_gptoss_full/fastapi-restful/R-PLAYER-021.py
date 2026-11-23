from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1001,
    "position": "Forward",
    "team": "FC Test",
    "league": "Test League"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body["squadNumber"] == 1001
# Delete the player
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204
# Verify deletion
get_resp = client.get(f"/players/squadnumber/{payload['squadNumber']}")
assert get_resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Ensure the squad number does not exist by attempting a GET first (ignore result)
client.get("/players/squadnumber/9999")
# Attempt to delete non‑existent player
resp = client.delete("/players/squadnumber/9999")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

payload = {
    "firstName": "Zero",
    "lastName": "Hero",
    "squadNumber": 0,
    "position": "Goalkeeper",
    "team": "Zero FC",
    "league": "Zero League"
}
# Create player with boundary squad number 0
create_resp = client.post("/players/", json=payload)
assert create_resp.status_code == 201
assert create_resp.json()["squadNumber"] == 0
# Delete the player
del_resp = client.delete("/players/squadnumber/0")
assert del_resp.status_code == 204
# Verify it is gone
get_resp = client.get("/players/squadnumber/0")
assert get_resp.status_code == 404
