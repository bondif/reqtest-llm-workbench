from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player
player = {"firstName": "John", "lastName": "Doe", "squadNumber": 10, "position": "Forward"}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
# delete player
del_resp = client.delete(f"/players/squadnumber/{player['squadNumber']}")
assert del_resp.status_code == 204
# verify deletion
get_resp = client.get(f"/players/squadnumber/{player['squadNumber']}")
assert get_resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
nonexistent = 9999
resp = client.delete(f"/players/squadnumber/{nonexistent}")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
player = {"firstName": "Alice", "lastName": "Smith", "squadNumber": 20, "position": "Midfielder"}
create = client.post("/players/", json=player)
assert create.status_code == 201
first_del = client.delete(f"/players/squadnumber/{player['squadNumber']}")
assert first_del.status_code == 204
second_del = client.delete(f"/players/squadnumber/{player['squadNumber']}")
assert second_del.status_code == 404
