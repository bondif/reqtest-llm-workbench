from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

# Create a new player
payload = {"name": "Test Player", "age": 25}
create_resp = client.post("/players", json=payload)
assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"
player_id = create_resp.json()["id"]

# Update the player
update_payload = {"name": "Updated Player", "age": 26}
put_resp = client.put(f"/players/{player_id}", json=update_payload)
assert put_resp.status_code == 200, f"Expected 200, got {put_resp.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

# Use a non-existent player ID
nonexistent_id = 999999
put_resp = client.put(f"/players/{nonexistent_id}", json={"name":"X","age":30})
assert put_resp.status_code == 404, f"Expected 404, got {put_resp.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

# Boundary ID 0
put_resp = client.put("/players/0", json={"name":"Boundary","age":20})
assert put_resp.status_code == 404, f"Expected 404, got {put_resp.status_code}"
