from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
# Create a player with a known squad number
payload = {
    "firstName": "John",
    "middleName": "A",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 99,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "FC Test",
    "league": "Test League",
    "starting11": true
}
post_resp = client.post("/players/", json=payload)
assert post_resp.status_code == 201
post_data = post_resp.json()
assert isinstance(post_data, dict)
assert "id" in post_data
player_id = post_data["id"]
# Retrieve by UUID
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
assert get_resp.json() == post_data

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
# Use a UUID that is extremely unlikely to exist
missing_id = str(uuid.uuid4())
resp = client.get(f"/players/{missing_id}")
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
payload = {
    "firstName": "Alice",
    "middleName": None,
    "lastName": "Smith",
    "dateOfBirth": "1995-05-05",
    "squadNumber": 55,
    "position": "Midfielder",
    "abbrPosition": "MID",
    "team": "FC Boundary",
    "league": "Boundary League",
    "starting11": false
}
# Create player
post_resp = client.post("/players/", json=payload)
assert post_resp.status_code == 201
player = post_resp.json()
player_id = player["id"]
squad_number = payload["squadNumber"]
# Delete via squad number
del_resp = client.delete(f"/players/squadnumber/{squad_number}")
assert del_resp.status_code == 204
# Attempt to retrieve by UUID after deletion
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 404
