from fastapi.testclient import TestClient
from main import app
import uuid
import random

client = TestClient(app)

# Ensure clean state
squad_number = 12345678
client.delete(f"/players/squadnumber/{squad_number}")

payload = {
    "firstName": "John",
    "middleName": None,
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": squad_number,
    "position": "Forward",
    "abbrPosition": "FW",
    "team": "TeamA",
    "league": "LeagueA",
    "starting11": True
}

r = client.post("/players/", json=payload)
assert r.status_code == 201
player_id = r.json()["id"]

r = client.get(f"/players/{player_id}")
assert r.status_code == 200
data = r.json()
assert data["position"] == "Forward"

# cleanup
r = client.delete(f"/players/squadnumber/{squad_number}")
assert r.status_code == 204

from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)

non_existent_id = uuid.uuid4()
r = client.get(f"/players/{non_existent_id}")
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
import uuid
import random
import string

client = TestClient(app)

# Ensure clean state
squad_number = 87654321
client.delete(f"/players/squadnumber/{squad_number}")

long_position = "P" * 255
payload = {
    "firstName": "Alice",
    "middleName": None,
    "lastName": "Smith",
    "dateOfBirth": "1985-05-05",
    "squadNumber": squad_number,
    "position": long_position,
    "abbrPosition": "LB",
    "team": "TeamB",
    "league": "LeagueB",
    "starting11": False
}

r = client.post("/players/", json=payload)
assert r.status_code == 201
player_id = r.json()["id"]

r = client.get(f"/players/{player_id}")
assert r.status_code == 200
data = r.json()
assert data["position"] == long_position

r = client.delete(f"/players/squadnumber/{squad_number}")
assert r.status_code == 204
