from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Create a new player
payload = {"name": "Test Player", "team": "Test Team"}
create_resp = client.post("/players", json=payload)
assert create_resp.status_code == 201
created = create_resp.json()
assert "id" in created
player_id = created["id"]
# Retrieve the created player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
player_data = get_resp.json()
assert player_data["id"] == player_id
assert player_data["name"] == payload["name"]

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
unknown_id = 999999
resp = client.get(f"/players/{unknown_id}")
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
boundary_id = 0
resp = client.get(f"/players/{boundary_id}")
assert resp.status_code == 404
