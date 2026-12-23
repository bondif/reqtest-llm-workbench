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
    "league": "League1",
    "starting11": True
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["squadNumber"] == 10
assert "id" in data
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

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
    "league": "League2",
    "starting11": False
}
r1 = client.post("/players/", json=payload)
assert r1.status_code == 201
r2 = client.post("/players/", json=payload)
assert r2.status_code == 409
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "Boundary",
    "middleName": None,
    "lastName": "Case",
    "dateOfBirth": "2000-01-01",
    "squadNumber": 0,
    "position": "Defender",
    "abbrPosition": "DF",
    "team": "TeamC",
    "league": "League3",
    "starting11": False
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["squadNumber"] == 0
assert "id" in data
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204
