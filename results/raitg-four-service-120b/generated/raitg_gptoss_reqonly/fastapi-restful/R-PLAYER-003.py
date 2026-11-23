from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Create a player (positive EP)
payload = {"name": "John Doe", "team": "A"}
r_create = client.post("/players", json=payload)
assert r_create.status_code == 201
created = r_create.json()
assert isinstance(created, dict)
assert "id" in created
player_id = created["id"]
# Retrieve the same player
r_get = client.get(f"/players/{player_id}")
assert r_get.status_code == 200
expected = {"id": player_id, "name": "John Doe", "team": "A"}
assert r_get.json() == expected

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

unknown_id = 999999
r = client.get(f"/players/{unknown_id}")
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

max_int_id = 2**31 - 1
r = client.get(f"/players/{max_int_id}")
assert r.status_code == 404
