from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

player = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 11,
    "position": "Forward"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
data = resp.json()
assert data["firstName"] == "John"
assert data["lastName"] == "Doe"
assert data["squadNumber"] == 11
assert "id" in data
assert resp.headers["Location"] == "/players/squadnumber/11"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

player = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 12,
    "position": "Midfielder"
}
# first creation succeeds
first = client.post("/players/", json=player)
assert first.status_code == 201
# duplicate attempt should be rejected
second = client.post("/players/", json=player)
assert second.status_code == 409
assert second.json()["detail"] == "A Player with this squad number already exists."

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

player = {
    "firstName": "Bob",
    "lastName": "Brown",
    "squadNumber": 13,
    "position": "Defender"
}
post_resp = client.post("/players/", json=player)
assert post_resp.status_code == 201
created = post_resp.json()
assert created["squadNumber"] == 13
# retrieve by squadNumber
get_resp = client.get(f"/players/squadnumber/{player['squadNumber']}")
assert get_resp.status_code == 200
retrieved = get_resp.json()
assert retrieved["id"] == created["id"]
assert retrieved["firstName"] == "Bob"
assert retrieved["squadNumber"] == 13
