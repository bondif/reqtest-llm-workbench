from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "dateOfBirth": "1990-01-01",
    "squadNumber": 12345,
    "position": "Forward"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["dateOfBirth"] == "1990-01-01"
assert isinstance(data.get("id"), str) and len(data["id"]) == 36

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "firstName": "Jane",
    "lastName": "Smith",
    "dateOfBirth": "1990-13-01",
    "squadNumber": 12346,
    "position": "Midfielder"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {
    "firstName": "Alice",
    "lastName": "Brown",
    "squadNumber": 12347,
    "position": "Defender"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data.get("dateOfBirth") is None
