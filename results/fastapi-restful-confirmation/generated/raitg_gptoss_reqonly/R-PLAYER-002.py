from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Create a player
create_resp = client.post("/players", json={"name": "John Doe", "age": 25, "team": "Team A"})
assert create_resp.status_code == 201
player = create_resp.json()
player_id = player["id"]

# Retrieve the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
retrieved = get_resp.json()
assert retrieved == player

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Attempt to retrieve non-existent player
resp = client.get("/players/999999")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Create a player to ensure system is initialized
create_resp = client.post("/players", json={"name": "Boundary Test", "age": 30, "team": "Team B"})
assert create_resp.status_code == 201
player = create_resp.json()

# Boundary test: ID 0
resp = client.get("/players/0")
assert resp.status_code == 404
