from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Create a player
payload = {"name": "John Doe", "age": 25}
response = client.post("/players", json=payload)
assert response.status_code == 201
player_id = response.json()["id"]
# Update the player
update_payload = {"name": "John Smith", "age": 26}
update_resp = client.put(f"/players/{player_id}", json=update_payload)
assert update_resp.status_code == 200
# Get the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
data = get_resp.json()
assert data["name"] == "John Smith"
assert data["age"] == 26

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Create a player
payload = {"name": "Jane Doe", "age": 30}
response = client.post("/players", json=payload)
assert response.status_code == 201
player_id = response.json()["id"]
# Attempt to update with missing name
update_payload = {"age": 31}
update_resp = client.put(f"/players/{player_id}", json=update_payload)
assert 400 <= update_resp.status_code < 500

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Create a player
payload = {"name": "Boundary", "age": 20}
response = client.post("/players", json=payload)
assert response.status_code == 201
player_id = response.json()["id"]
# Boundary: name max length 255
max_name = "A" * 255
update_payload = {"name": max_name, "age": 21}
update_resp = client.put(f"/players/{player_id}", json=update_payload)
assert update_resp.status_code == 200
# Get and verify
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
data = get_resp.json()
assert data["name"] == max_name
assert data["age"] == 21
