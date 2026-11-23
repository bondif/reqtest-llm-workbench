from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "first_name": "Alice",
    "last_name": "Smith",
    "squad_number": 101,
    "position": "Midfielder"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.headers["Location"] == f"/players/squadnumber/{payload['squad_number']}"
data = resp.json()
assert isinstance(data.get("id"), str)
assert data["first_name"] == payload["first_name"]
assert data["last_name"] == payload["last_name"]
assert data["squad_number"] == payload["squad_number"]
assert data["position"] == payload["position"]

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "first_name": "Bob",
    "last_name": "Jones",
    "squad_number": 102,
    "position": "Defender"
}
first = client.post("/players/", json=payload)
assert first.status_code == 201
second = client.post("/players/", json=payload)
assert second.status_code == 409
assert second.json()["detail"] == "A Player with this squad number already exists."


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {
    "first_name": "Charlie",
    "last_name": "Brown",
    "squad_number": 1,
    "position": "Goalkeeper"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.headers["Location"] == f"/players/squadnumber/{payload['squad_number']}"
assert resp.json()["squad_number"] == 1
