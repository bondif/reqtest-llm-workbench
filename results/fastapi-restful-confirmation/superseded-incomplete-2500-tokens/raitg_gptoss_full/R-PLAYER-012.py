from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
# Create a new player
create_resp = client.post("/players", json={"name":"John Doe","team":"Team A"})
assert create_resp.status_code == 201
player_id = create_resp.json()["id"]
# Update the player
update_resp = client.put(f"/players/{player_id}", json={"name":"John Updated","team":"Team A"})
assert update_resp.status_code == 200


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
resp = client.put("/players/9999", json={"name":"Nonexistent","team":"None"})
assert resp.status_code == 404


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
resp = client.put("/players/0", json={"name":"Boundary","team":"None"})
assert resp.status_code == 404
