from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Alice", "squadNumber": 10, "position": "Forward"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body["name"] == "Alice"
assert json_body["squadNumber"] == 10
assert json_body["position"] == "Forward"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create the initial player
first = {"name": "Bob", "squadNumber": 20, "position": "Midfielder"}
resp1 = client.post("/players/", json=first)
assert resp1.status_code == 201
# attempt duplicate
dup = {"name": "Charlie", "squadNumber": 20, "position": "Defender"}
resp2 = client.post("/players/", json=dup)
assert resp2.status_code == 409
err = resp2.json()
assert "detail" in err
assert err["detail"] != ""

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with boundary squadNumber
base = {"name": "Dave", "squadNumber": 0, "position": "Goalkeeper"}
resp_base = client.post("/players/", json=base)
assert resp_base.status_code == 201
# duplicate using same boundary value
dup = {"name": "Eve", "squadNumber": 0, "position": "Forward"}
resp_dup = client.post("/players/", json=dup)
assert resp_dup.status_code == 409
payload = resp_dup.json()
assert payload.get("detail") is not None
