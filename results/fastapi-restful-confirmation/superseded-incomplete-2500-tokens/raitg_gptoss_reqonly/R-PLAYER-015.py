from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player
create_resp = client.post("/players", json={"name":"Test Player"})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

# Delete the player
delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code == 200

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

resp = client.delete("/players/999999999")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

resp = client.delete("/players/0")
assert resp.status_code == 404
