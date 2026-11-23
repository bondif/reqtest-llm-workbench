from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
response = client.get("/players/")
assert response.status_code == 200
players = response.json()
assert isinstance(players, list)
for p in players:
    assert isinstance(p, dict)
    assert "id" in p
    assert "name" in p

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
response = client.get("/players/does-not-exist")
assert response.status_code == 404

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
new_player = {"name": "Solo", "team": "Lone"}
post_resp = client.post("/players/", json=new_player)
assert post_resp.status_code == 200
created = post_resp.json()
assert "id" in created
player_id = created["id"]
get_resp = client.get("/players/")
assert get_resp.status_code == 200
players = get_resp.json()
assert isinstance(players, list)
assert len(players) == 1
assert players[0]["id"] == player_id
assert players[0]["name"] == "Solo"
