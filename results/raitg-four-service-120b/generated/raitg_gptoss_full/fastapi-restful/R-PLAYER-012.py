from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# create a player
payload = {
    "firstName": "John",
    "middleName": None,
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 10,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamA",
    "league": "LeagueA",
    "starting11": True,
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
# update same player
update_payload = payload.copy()
update_payload["team"] = "TeamB"
resp = client.put("/players/squadnumber/10", json=update_payload)
assert resp.status_code == 204
# verify update
resp = client.get("/players/squadnumber/10")
assert resp.status_code == 200
assert resp.json()["team"] == "TeamB"
# cleanup
resp = client.delete("/players/squadnumber/10")
assert resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Alice",
    "middleName": None,
    "lastName": "Smith",
    "dateOfBirth": "1995-05-05",
    "squadNumber": 9999,
    "position": "Midfielder",
    "abbrPosition": "MID",
    "team": "TeamX",
    "league": "LeagueX",
    "starting11": False,
}
resp = client.put("/players/squadnumber/9999", json=payload)
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Bob",
    "middleName": None,
    "lastName": "Zero",
    "dateOfBirth": "2000-01-01",
    "squadNumber": 0,
    "position": "Goalkeeper",
    "abbrPosition": "GK",
    "team": "TeamZero",
    "league": "LeagueZero",
    "starting11": False,
}
resp = client.put("/players/squadnumber/0", json=payload)
assert resp.status_code == 404
