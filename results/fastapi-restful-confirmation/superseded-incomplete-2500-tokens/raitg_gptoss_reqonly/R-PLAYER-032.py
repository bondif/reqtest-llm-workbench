from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a player with squadNumber 10
payload = {"name": "John Doe", "squadNumber": 10}
response = client.post("/players", json=payload)
assert response.status_code == 201
player_id = response.json()["id"]

# Retrieve the created player
response = client.get(f"/players/{player_id}")
assert response.status_code == 200
data = response.json()
assert data["squadNumber"] == 10

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Attempt to retrieve a non-existent player
response = client.get("/players/999999")
assert response.status_code == 404

from app import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Create a player with the lowest valid squadNumber (0)
payload = {"name": "Boundary Player", "squadNumber": 0}
response = client.post("/players", json=payload)
assert response.status_code == 201
player_id = response.json()["id"]

# Retrieve the created player
response = client.get(f"/players/{player_id}")
assert response.status_code == 200
data = response.json()
assert data["squadNumber"] == 0
