from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# create player
player = {
    "first_name": "John",
    "last_name": "Doe",
    "squad_number": 10,
    "position": "Midfielder"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
player_id = resp.json()["id"]
player["id"] = player_id
# update player
updated = player.copy()
updated["first_name"] = "Jane"
resp = client.put(f"/players/{player_id}", json=updated)
assert resp.status_code == 204
# verify update
resp = client.get(f"/players/{player_id}")
assert resp.status_code == 200
assert resp.json()["firstName"] == "Jane"


from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
player = {
    "first_name": "Alice",
    "last_name": "Smith",
    "squad_number": 20,
    "position": "Defender"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
player_id = resp.json()["id"]
player["id"] = player_id
# mismatched body id
bad_body = player.copy()
bad_body["id"] = player_id + 1
resp = client.put(f"/players/{player_id}", json=bad_body)
assert resp.status_code == 400


from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
player = {
    "first_name": "Bob",
    "last_name": "Zero",
    "squad_number": 0,
    "position": "Goalkeeper"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
player_id = resp.json()["id"]
player["id"] = player_id
# update with same id
updated = player.copy()
updated["first_name"] = "Bobby"
resp = client.put(f"/players/{player_id}", json=updated)
assert resp.status_code == 204
