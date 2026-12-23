from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player to delete
create_resp = client.post("/players", json={"name": "TestPlayerPos", "team": "TeamA"})
assert create_resp.status_code == 201, f"Player creation failed: {create_resp.text}"
player_id = create_resp.json()["id"]

# Delete the player
delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code in (200, 204), f"Delete failed: {delete_resp.text}"

# Verify deletion by attempting to GET the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 404, f"Player still exists after delete: {get_resp.text}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

non_existent_id = 9999999

# Attempt to delete non-existent player
delete_resp = client.delete(f"/players/{non_existent_id}")
assert delete_resp.status_code == 404, f"Expected 404 for non-existent player, got {delete_resp.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player to delete twice
create_resp = client.post("/players", json={"name": "TestPlayerBoundary", "team": "TeamB"})
assert create_resp.status_code == 201, f"Player creation failed: {create_resp.text}"
player_id = create_resp.json()["id"]

# First delete
first_delete = client.delete(f"/players/{player_id}")
assert first_delete.status_code in (200, 204), f"First delete failed: {first_delete.text}"

# Second delete
second_delete = client.delete(f"/players/{player_id}")
assert second_delete.status_code == 404, f"Second delete did not return 404: {second_delete.text}"
