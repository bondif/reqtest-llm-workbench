from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 9999,
    "position": "Forward"
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
player = r.json()
assert player["squadNumber"] == 9999
assert player["firstName"] == "John"
assert player["lastName"] == "Doe"
assert player["position"] == "Forward"
assert "id" in player
player_id = player["id"]

r2 = client.get(f"/players/{player_id}")
assert r2.status_code == 200
data = r2.json()
assert data == player

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)
nonexistent_id = str(uuid.uuid4())
r = client.get(f"/players/{nonexistent_id}")
assert r.status_code == 404

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

payload = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 8888,
    "position": "Midfielder"
}
r = client.post("/players/", json=payload)
assert r.status_code == 201
player = r.json()
player_id = player["id"]

r2 = client.get(f"/players/{player_id}")
assert r2.status_code == 200
data = r2.json()
assert data["middleName"] is None
assert data["dateOfBirth"] is None
assert data["abbrPosition"] is None
assert data["team"] is None
assert data["league"] is None
assert data["starting11"] is None
