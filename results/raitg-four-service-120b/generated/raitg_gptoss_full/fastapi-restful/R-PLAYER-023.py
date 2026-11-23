from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1,
    "position": "Forward"
}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["squadNumber"] == 1
assert isinstance(data["id"], str) and len(data["id"]) == 36

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "Jane",
    "lastName": "Doe",
    "squadNumber": -5,
    "position": "Midfielder"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422
json_body = response.json()
assert "detail" in json_body

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {
    "firstName": "Alice",
    "lastName": "Smith",
    "squadNumber": 0,
    "position": "Defender"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422
json_body = response.json()
assert "detail" in json_body
