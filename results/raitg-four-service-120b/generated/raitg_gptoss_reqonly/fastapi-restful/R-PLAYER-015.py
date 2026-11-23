from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player
create_resp = client.post('/players', json={"name": "Alice", "team": "TeamX"})
assert create_resp.status_code == 201
player = create_resp.json()
assert isinstance(player, dict)
assert "id" in player
player_id = player["id"]
assert isinstance(player_id, int)
# delete the newly created player
del_resp = client.delete(f'/players/{player_id}')
assert del_resp.status_code == 204
assert del_resp.content == b''

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
unknown_id = 999999
resp = client.delete(f'/players/{unknown_id}')
assert resp.status_code == 404
assert resp.json() == {"detail": "Player not found"}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
boundary_id = 0
resp = client.delete(f'/players/{boundary_id}')
assert resp.status_code == 404
assert resp.json() == {"detail": "Player not found"}
