from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

# Create player
response = client.post("/players", json={"name":"Boundary Test Player"})
assert response.status_code in (200,201)
player_id = response.json().get("id") or response.json().get("playerId") or response.json().get("player_id")
assert player_id is not None

# Delete player
del_resp = client.delete(f"/players/{player_id}")
assert del_resp.status_code >= 200 and del_resp.status_code < 300

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

nonexistent_id = "nonexistent-12345"

# Delete non-existent player
del_resp = client.delete(f"/players/{nonexistent_id}")
assert del_resp.status_code == 404

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

# Create player
resp = client.post("/players", json={"name":"Boundary Test Player 2"})
assert resp.status_code in (200,201)
player_id = resp.json().get("id") or resp.json().get("playerId") or resp.json().get("player_id")
assert player_id is not None

# First delete
first_resp = client.delete(f"/players/{player_id}")
assert first_resp.status_code >= 200 and first_resp.status_code < 300

# Second delete
second_resp = client.delete(f"/players/{player_id}")
assert second_resp.status_code == 404
