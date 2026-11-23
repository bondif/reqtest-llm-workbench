from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 10,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamX",
    "league": "LeagueY",
    "starting11": True,
}
# create
r = client.post("/players/", json=payload)
assert r.status_code == 201
player = r.json()
assert player["squadNumber"] == 10
# first PUT
r = client.put("/players/squadnumber/10", json=payload)
assert r.status_code == 204
# second identical PUT
r = client.put("/players/squadnumber/10", json=payload)
assert r.status_code == 204
# verify unchanged
r = client.get("/players/squadnumber/10")
assert r.status_code == 200
expected = {
    "id": player["id"],
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 10,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamX",
    "league": "LeagueY",
    "starting11": True,
}
assert r.json() == expected
# cleanup
r = client.delete("/players/squadnumber/10")
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 20,
    "position": "Midfielder",
}
# create
r = client.post("/players/", json=payload)
assert r.status_code == 201
player = r.json()
assert player["squadNumber"] == 20
# mismatched PUT
bad_payload = payload.copy()
bad_payload["squadNumber"] = 99
r = client.put("/players/squadnumber/20", json=bad_payload)
assert r.status_code == 400
# cleanup
r = client.delete("/players/squadnumber/20")
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Bob",
    "lastName": "Lee",
    "squadNumber": 1,
    "position": "Goalkeeper",
}
# create
r = client.post("/players/", json=payload)
assert r.status_code == 201
player = r.json()
assert player["squadNumber"] == 1
# first PUT
r = client.put("/players/squadnumber/1", json=payload)
assert r.status_code == 204
# second PUT
r = client.put("/players/squadnumber/1", json=payload)
assert r.status_code == 204
# verify unchanged
r = client.get("/players/squadnumber/1")
assert r.status_code == 200
expected = {
    "id": player["id"],
    "firstName": "Bob",
    "middleName": None,
    "lastName": "Lee",
    "dateOfBirth": None,
    "squadNumber": 1,
    "position": "Goalkeeper",
    "abbrPosition": None,
    "team": None,
    "league": None,
    "starting11": None,
}
assert r.json() == expected
# cleanup
r = client.delete("/players/squadnumber/1")
assert r.status_code == 204
