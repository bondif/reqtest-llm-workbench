from fastapi.testclient import TestClient
from main import app
import re

client = TestClient(app)

payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 42,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamX",
    "league": "LeagueY",
    "starting11": true
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.headers["Location"] == "/players/squadnumber/42"
created = resp.json()
assert isinstance(created, dict)
assert created["squadNumber"] == 42
assert re.fullmatch(r"[0-9a-fA-F-]{36}", created["id"])

resp2 = client.get(f"/players/squadnumber/{payload['squadNumber']}")
assert resp2.status_code == 200
retrieved = resp2.json()
assert retrieved["id"] == created["id"]
assert retrieved["squadNumber"] == payload["squadNumber"]

del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
import re

client = TestClient(app)

payload = {
    "firstName": "Alice",
    "middleName": None,
    "lastName": "Smith",
    "dateOfBirth": "1992-05-10",
    "squadNumber": 99,
    "position": "Midfielder",
    "abbrPosition": "MID",
    "team": "TeamY",
    "league": "LeagueZ",
    "starting11": false
}
# first creation – should succeed
first = client.post("/players/", json=payload)
assert first.status_code == 201
created_id = first.json()["id"]
# duplicate creation – should fail with 409
second = client.post("/players/", json=payload)
assert second.status_code == 409
# cleanup
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
import re

client = TestClient(app)

payload = {
    "firstName": "Bob",
    "middleName": None,
    "lastName": "Brown",
    "dateOfBirth": "1988-12-12",
    "squadNumber": 1,
    "position": "Defender",
    "abbrPosition": "DEF",
    "team": "TeamZ",
    "league": "LeagueA",
    "starting11": true
}
# create minimal squad number
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
player_id = resp.json()["id"]
# retrieve all players – first call should be a cache miss
all_resp = client.get("/players/")
assert all_resp.status_code == 200
assert all_resp.headers["X-Cache"] == "MISS"
players = all_resp.json()
assert any(p["id"] == player_id and p["squadNumber"] == 1 for p in players)
# cleanup
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204
