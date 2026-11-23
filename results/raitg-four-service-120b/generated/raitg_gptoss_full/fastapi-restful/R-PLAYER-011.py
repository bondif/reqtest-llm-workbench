from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with squad_number 10
payload = {"first_name": "Alice", "last_name": "Smith", "squad_number": 10, "position": "Midfielder"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
# update with matching squad_number
update_payload = payload.copy()
resp = client.put("/players/squadnumber/10", json=update_payload)
assert resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with squad_number 20
payload = {"first_name": "Bob", "last_name": "Jones", "squad_number": 20, "position": "Defender"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
# attempt update with mismatching squad_number (21)
bad_payload = payload.copy()
bad_payload["squad_number"] = 21
resp = client.put("/players/squadnumber/20", json=bad_payload)
assert resp.status_code == 400

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with squad_number 0 (boundary value)
payload = {"first_name": "Carol", "last_name": "Lee", "squad_number": 0, "position": "Goalkeeper"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
# mismatching update: body squad_number 1 vs path 0
bad_payload = payload.copy()
bad_payload["squad_number"] = 1
resp = client.put("/players/squadnumber/0", json=bad_payload)
assert resp.status_code == 400
