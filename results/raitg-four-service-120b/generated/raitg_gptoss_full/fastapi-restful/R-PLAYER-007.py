from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

# ---- Action: create a new player ----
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
    "starting11": true
}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
resp_json = resp.json()
assert resp_json["squadNumber"] == 10
assert isinstance(resp_json["id"], str)  # UUID string
assert resp.headers["Location"] == f"/players/squadnumber/{payload['squadNumber']}"

# ---- Action: retrieve the same player ----
get_resp = client.get(f"/players/squadnumber/{payload['squadNumber']}")
assert get_resp.status_code == 200
assert get_resp.json()["squadNumber"] == 10

# ---- Cleanup: delete the player ----
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

payload = {
    "firstName": "Alice",
    "middleName": null,
    "lastName": "Smith",
    "dateOfBirth": "1992-05-15",
    "squadNumber": 20,
    "position": "Midfielder",
    "abbrPosition": "MID",
    "team": "TeamA",
    "league": "LeagueB",
    "starting11": false
}
# First creation should succeed
first = client.post('/players/', json=payload)
assert first.status_code == 201
# Duplicate creation should fail with 409
second = client.post('/players/', json=payload)
assert second.status_code == 409
assert second.json()["detail"] == "A Player with this squad number already exists."
# Cleanup
cleanup = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert cleanup.status_code == 204

from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

payload = {
    "firstName": "Zero",
    "middleName": null,
    "lastName": "Hero",
    "dateOfBirth": "2000-01-01",
    "squadNumber": 0,
    "position": "Goalkeeper",
    "abbrPosition": "GK",
    "team": "TeamZero",
    "league": "LeagueZero",
    "starting11": true
}
# Create with squadNumber 0 (boundary value)
first = client.post('/players/', json=payload)
assert first.status_code == 201
assert first.json()["squadNumber"] == 0
# Attempt duplicate creation
second = client.post('/players/', json=payload)
assert second.status_code == 409
assert second.json()["detail"] == "A Player with this squad number already exists."
# Cleanup
cleanup = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert cleanup.status_code == 204
