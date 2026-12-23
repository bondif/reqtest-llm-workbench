from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 10,
    "position": "Forward",
    "abbrPosition": "FW",
    "team": "TeamA",
    "league": "LeagueA",
    "starting11": True
}

r = client.post("/players/", json=payload)
assert r.status_code == 201
assert "Location" in r.headers
loc = r.headers["Location"]
assert loc == f"/players/{r.json()['id']}"
assert r.json()["squadNumber"] == 10

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {
    "firstName": "Jane",
    "middleName": "B",
    "lastName": "Smith",
    "dateOfBirth": "1992-02-02",
    "squadNumber": 20,
    "position": "Midfielder",
    "abbrPosition": "MF",
    "team": "TeamB",
    "league": "LeagueB",
    "starting11": False
}

r1 = client.post("/players/", json=payload)
assert r1.status_code == 201

r2 = client.post("/players/", json=payload)
assert r2.status_code == 409
assert "Location" not in r2.headers

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {
    "firstName": "Bob",
    "middleName": None,
    "lastName": "Brown",
    "dateOfBirth": "1985-05-05",
    "squadNumber": 1,
    "position": "Defender",
    "abbrPosition": "DF",
    "team": "TeamC",
    "league": "LeagueC",
    "starting11": True
}

r = client.post("/players/", json=payload)
assert r.status_code == 201
assert "Location" in r.headers
loc = r.headers["Location"]
assert loc == f"/players/{r.json()['id']}"
uuid_str = r.json()['id']
assert len(uuid_str) == 36
assert loc.endswith(uuid_str)
