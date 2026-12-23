from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
# Clean up any existing players to guarantee an empty table
r = client.get("/players/")
for p in r.json():
    client.delete(f"/players/squadnumber/{p['squadNumber']}")
# Perform the test
r = client.get("/players/")
assert r.status_code == 200
assert r.json() == []

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
# Perform the negative test
r = client.patch("/players/")
assert r.status_code == 405

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
# Clean up any existing players
r = client.get("/players/")
for p in r.json():
    client.delete(f"/players/squadnumber/{p['squadNumber']}")
# Create a new player
payload = {
    'firstName': 'John',
    'lastName': 'Doe',
    'squadNumber': 1,
    'position': 'Forward'
}
post_resp = client.post("/players/", json=payload)
assert post_resp.status_code == 201
# Retrieve all players
get_resp = client.get("/players/")
players = get_resp.json()
assert get_resp.status_code == 200
assert len(players) == 1
assert players[0]['squadNumber'] == 1
# Clean up
client.delete("/players/squadnumber/1")
