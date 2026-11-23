from fastapi.testclient import TestClient
from main import app
import uuid
client = TestClient(app)
# Create a player with a unique squad number
payload = {
    "firstName": "John",
    "middleName": None,
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 9999,
    "position": "Forward",
    "abbrPosition": "FWD",
    "team": "TeamA",
    "league": "LeagueA",
    "starting11": True
}
post_resp = client.post("/players/", json=payload)
assert post_resp.status_code == 201
player = post_resp.json()
player_id = player["id"]
# Retrieve the same player by UUID
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
assert get_resp.json() == player
# Clean up the created player
del_resp = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
import uuid
client = TestClient(app)
unknown_id = str(uuid.uuid4())
resp = client.get(f"/players/{unknown_id}")
assert resp.status_code == 404
assert resp.json().get("detail") == "Not Found"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
zero_uuid = "00000000-0000-0000-0000-000000000000"
resp = client.get(f"/players/{zero_uuid}")
assert resp.status_code == 404
assert resp.json().get("detail") == "Not Found"
