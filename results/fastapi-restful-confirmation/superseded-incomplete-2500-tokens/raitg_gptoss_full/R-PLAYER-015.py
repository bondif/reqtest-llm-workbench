from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player
create_resp = client.post("/players", json={"name":"John Doe","team":"Team A"})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

# Delete the player
delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code == 200

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Delete unknown player
delete_resp = client.delete("/players/999999")
assert delete_resp.status_code == 404

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Delete with ID=0
delete_resp = client.delete("/players/0")
assert delete_resp.status_code == 404
