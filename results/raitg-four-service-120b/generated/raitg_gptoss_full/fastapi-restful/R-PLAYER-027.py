from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "Ada",
    "lastName": "Lovelace",
    "squadNumber": 1001,
    "position": "Midfielder"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.headers["Location"] == f"/players/squadnumber/{payload['squadNumber']}"
body = resp.json()
assert body["squadNumber"] == payload["squadNumber"]
# cleanup
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "Grace",
    "lastName": "Hopper",
    "squadNumber": 2002,
    "position": "Defender"
}
# ensure the player exists
first = client.post("/players/", json=payload)
assert first.status_code == 201
# attempt duplicate creation
dup = client.post("/players/", json=payload)
assert dup.status_code == 409
assert "Location" not in dup.headers
# cleanup
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "firstName": "Alan",
    "lastName": "Turing",
    "squadNumber": 0,
    "position": "Goalkeeper"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.headers["Location"] == "/players/squadnumber/0"
body = resp.json()
assert body["squadNumber"] == 0
# cleanup
del_resp = client.delete("/players/squadnumber/0")
assert del_resp.status_code == 204
