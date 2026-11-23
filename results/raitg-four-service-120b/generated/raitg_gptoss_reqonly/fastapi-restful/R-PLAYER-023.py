from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"name": "John Doe", "position": "Forward", "squadNumber": 42}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["name"] == "John Doe"
assert data["position"] == "Forward"
assert data["squadNumber"] == 42

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"name": "Jane Doe", "position": "Midfielder", "squadNumber": -5}
response = client.post("/players/", json=payload)
assert response.status_code == 422
error = response.json()
assert isinstance(error, dict)
assert "detail" in error

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"name": "Bob", "position": "Defender", "squadNumber": 1}
response = client.post("/players/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["squadNumber"] == 1
assert data["name"] == "Bob"
assert data["position"] == "Defender"
