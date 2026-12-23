from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
response = client.delete("/players/")
assert response.status_code == 405, f"Expected 405, got {response.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
player_data = {"name": "Test Player", "team": "Test Team"}
create_resp = client.post("/players/", json=player_data)
assert create_resp.status_code == 201, f"Player creation failed: {create_resp.status_code}"
player_id = create_resp.json()["id"]
# Delete the player
 del_resp = client.delete(f"/players/{player_id}")
assert del_resp.status_code == 204, f"Expected 204, got {del_resp.status_code}"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
boundary_resp = client.delete("/players")
assert boundary_resp.status_code == 405, f"Expected 405, got {boundary_resp.status_code}"
