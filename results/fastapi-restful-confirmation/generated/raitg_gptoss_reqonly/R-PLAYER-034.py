from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Create a player with a non-empty position
player_name = f"TestPlayer_{uuid.uuid4()}"
payload = {"name": player_name, "position": "Forward"}
create_resp = client.post("/players", json=payload)
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

# Retrieve the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
data = get_resp.json()
assert data["name"] == player_name
assert data["position"] == "Forward"

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Attempt to retrieve a non-existent player
non_existent_id = 999999
resp = client.get(f"/players/{non_existent_id}")
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Create a player with an empty position
player_name = f"BoundaryPlayer_{uuid.uuid4()}"
payload = {"name": player_name, "position": ""}
create_resp = client.post("/players", json=payload)
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]

# Retrieve the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
data = get_resp.json()
assert data["position"] == ""
