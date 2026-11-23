from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player
player = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1001,
    "position": "Forward"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
# update the same player with a valid body
update = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1001,
    "position": "Midfielder"
}
resp = client.put("/players/squadnumber/1001", json=update)
assert resp.status_code == 204

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
player = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 1002,
    "position": "Goalkeeper"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
# PUT without a body (no json argument)
resp = client.put("/players/squadnumber/1002")
assert resp.status_code == 422

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
player = {
    "firstName": "Bob",
    "lastName": "Brown",
    "squadNumber": 1003,
    "position": "Defender"
}
resp = client.post("/players/", json=player)
assert resp.status_code == 201
# PUT with empty JSON body
resp = client.put("/players/squadnumber/1003", json={})
assert resp.status_code == 422
