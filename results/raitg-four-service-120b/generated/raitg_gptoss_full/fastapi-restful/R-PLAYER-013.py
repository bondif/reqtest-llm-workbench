from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "first_name": "John",
    "middle_name": None,
    "last_name": "Doe",
    "date_of_birth": "1990-01-01",
    "squad_number": 10,
    "position": "Forward",
    "abbr_position": "FWD",
    "team": "TeamA",
    "league": "LeagueA",
    "starting11": True
}
# Create player
r = client.post("/players/", json=payload)
assert r.status_code == 201
# Update player with a different team
update_payload = payload.copy()
update_payload["team"] = "TeamB"
r = client.put("/players/squadnumber/10", json=update_payload)
assert r.status_code == 204

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "first_name": "Alice",
    "middle_name": None,
    "last_name": "Smith",
    "date_of_birth": "1992-05-15",
    "squad_number": 20,
    "position": "Midfielder",
    "abbr_position": "MID",
    "team": "TeamX",
    "league": "LeagueX",
    "starting11": False
}
# Create player
r = client.post("/players/", json=payload)
assert r.status_code == 201
# Mismatched squad number in body
bad_payload = payload.copy()
bad_payload["squad_number"] = 21
r = client.put("/players/squadnumber/20", json=bad_payload)
assert r.status_code == 400

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "first_name": "Bob",
    "middle_name": None,
    "last_name": "Zero",
    "date_of_birth": "2000-01-01",
    "squad_number": 0,
    "position": "Goalkeeper",
    "abbr_position": "GK",
    "team": "TeamZero",
    "league": "LeagueZero",
    "starting11": True
}
# Create player with squad_number 0
r = client.post("/players/", json=payload)
assert r.status_code == 201
# Update same player
r = client.put("/players/squadnumber/0", json=payload)
assert r.status_code == 204
