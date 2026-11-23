from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
player = {"firstName": "John", "lastName": "Doe", "squadNumber": 99, "position": "Forward"}
create_resp = client.post("/players/", json=player)
assert create_resp.status_code == 201
assert create_resp.json()["squadNumber"] == 99
delete_resp = client.delete(f"/players/squadnumber/{player['squadNumber']}")
assert delete_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.delete("/players/squadnumber/123456")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
max_int = 2147483647
resp = client.delete(f"/players/squadnumber/{max_int}")
assert resp.status_code == 404
