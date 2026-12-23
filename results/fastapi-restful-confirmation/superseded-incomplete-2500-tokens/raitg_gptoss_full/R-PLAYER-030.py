from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player
create_resp = client.post("/players", json={"name":"Test Player","team":"Team A"})
assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"
player_id = create_resp.json()["id"]

# Delete the player
delete_resp = client.delete(f"/players/{player_id}")
assert delete_resp.status_code in (200, 204), f"Expected 2xx, got {delete_resp.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

non_existent_id = 9999999999
delete_resp = client.delete(f"/players/{non_existent_id}")
assert delete_resp.status_code == 404, f"Expected 404, got {delete_resp.status_code}"

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create a player
create_resp = client.post("/players", json={"name":"Boundary Player","team":"Team B"})
assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"
player_id = create_resp.json()["id"]

# First delete
first_resp = client.delete(f"/players/{player_id}")
assert first_resp.status_code in (200, 204), f"Expected 2xx, got {first_resp.status_code}"

# Second delete
second_resp = client.delete(f"/players/{player_id}")
assert second_resp.status_code == 404, f"Expected 404, got {second_resp.status_code}"
