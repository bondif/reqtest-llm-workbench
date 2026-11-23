from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player with a known id
create_resp = client.post('/players', json={"id": 123, "name": "Alice", "team": "A"})
assert create_resp.status_code == 201 or create_resp.status_code == 200
player = create_resp.json()
assert player["id"] == 123
# update with matching id
update_resp = client.put(f"/players/{player['id']}", json={"id": 123, "name": "Alice Updated", "team": "A"})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["id"] == 123
assert updated["name"] == "Alice Updated"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player with id 200
create_resp = client.post('/players', json={"id": 200, "name": "Bob", "team": "B"})
assert create_resp.status_code == 201 or create_resp.status_code == 200
player = create_resp.json()
assert player["id"] == 200
# attempt update with mismatched path id (201) vs body id (200)
bad_resp = client.put('/players/201', json={"id": 200, "name": "Bob Bad", "team": "B"})
assert bad_resp.status_code == 400

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with boundary id 0
create_resp = client.post('/players', json={"id": 0, "name": "Zero", "team": "Z"})
assert create_resp.status_code == 201 or create_resp.status_code == 200
player = create_resp.json()
assert player["id"] == 0
# update with matching boundary id
update_resp = client.put('/players/0', json={"id": 0, "name": "Zero Updated", "team": "Z"})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["id"] == 0
assert updated["name"] == "Zero Updated"
