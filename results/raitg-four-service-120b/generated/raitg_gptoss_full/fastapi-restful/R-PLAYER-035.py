from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 1001,
    "position": "Forward"
}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["squadNumber"] == 1001
assert "id" in data
import uuid
assert isinstance(uuid.UUID(data["id"]), uuid.UUID)
assert response.headers["Location"] == "/players/squadnumber/1001"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Jane",
    "lastName": "Smith",
    "squadNumber": "not-an-int",
    "position": "Midfielder"
}
response = client.post("/players/", json=payload)
assert response.status_code == 422

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    "firstName": "Alice",
    "lastName": "Brown",
    "squadNumber": 1,
    "position": "Goalkeeper"
}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["squadNumber"] == 1
assert "id" in data
import uuid
assert isinstance(uuid.UUID(data["id"]), uuid.UUID)
assert response.headers["Location"] == "/players/squadnumber/1"
