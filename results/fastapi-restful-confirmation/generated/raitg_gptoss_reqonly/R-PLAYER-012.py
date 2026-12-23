from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Create a player
payload = {"name":"Test Player","age":30,"team":"Test Team"}
r = client.post("/players", json=payload)
assert r.status_code == 201
player = r.json()
player_id = player["id"]

# Update the player
update_payload = {"name":"Test Player","age":31,"team":"Test Team"}
r = client.put(f"/players/{player_id}", json=update_payload)
assert r.status_code == 200
updated = r.json()
assert updated == {"id": player_id, "name":"Test Player","age":31,"team":"Test Team"}

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

unknown_id = 999999
r = client.put(f"/players/{unknown_id}", json={"name":"X","age":20,"team":"Y"})
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

boundary_id = 0
r = client.put(f"/players/{boundary_id}", json={"name":"X","age":20,"team":"Y"})
assert r.status_code == 404
