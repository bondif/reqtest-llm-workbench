from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a new player
create_resp = client.post("/players", json={"name": "John Doe", "team": "Team A"})
assert create_resp.status_code == 201, f"Expected 201 Created, got {create_resp.status_code}"
player_id = create_resp.json()["id"]

# Delete the created player
delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code == 204, f"Expected 204 No Content, got {delete_resp.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Attempt to delete a non-existent player
non_existent_id = "999999"
delete_resp = client.delete(f"/players/{non_existent_id}")
assert delete_resp.status_code == 404, f"Expected 404 Not Found, got {delete_resp.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Attempt to delete a player with boundary ID 0
boundary_id = "0"
delete_resp = client.delete(f"/players/{boundary_id}")
assert delete_resp.status_code == 404, f"Expected 404 Not Found, got {delete_resp.status_code}"
