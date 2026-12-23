from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Create two players
player1_name = f"Player_{uuid.uuid4().hex[:6]}"
player2_name = f"Player_{uuid.uuid4().hex[:6]}"
resp1 = client.post("/players", json={"name": player1_name, "squadNumber": 10})
resp2 = client.post("/players", json={"name": player2_name, "squadNumber": 20})
assert resp1.status_code == 201
assert resp2.status_code == 201
player1_id = resp1.json()["id"]
player2_id = resp2.json()["id"]

# Update player1's squadNumber to a new unique number 30
update_resp = client.put(f"/players/{player1_id}", json={"name": player1_name, "squadNumber": 30})
assert update_resp.status_code == 200
assert update_resp.json()["squadNumber"] == 30

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Create two players
player1_name = f"Player_{uuid.uuid4().hex[:6]}"
player2_name = f"Player_{uuid.uuid4().hex[:6]}"
resp1 = client.post("/players", json={"name": player1_name, "squadNumber": 11})
resp2 = client.post("/players", json={"name": player2_name, "squadNumber": 22})
assert resp1.status_code == 201
assert resp2.status_code == 201
player1_id = resp1.json()["id"]
player2_id = resp2.json()["id"]

# Attempt to update player1's squadNumber to player2's squadNumber (conflict)
conflict_resp = client.put(f"/players/{player1_id}", json={"name": player1_name, "squadNumber": 22})
assert conflict_resp.status_code == 409

from main import app
from fastapi.testclient import TestClient
import uuid

client = TestClient(app)

# Create a player
player_name = f"Player_{uuid.uuid4().hex[:6]}"
resp = client.post("/players", json={"name": player_name, "squadNumber": 33})
assert resp.status_code == 201
player_id = resp.json()["id"]

# Update player with same squadNumber (no conflict)
same_resp = client.put(f"/players/{player_id}", json={"name": player_name, "squadNumber": 33})
assert same_resp.status_code == 200
assert same_resp.json()["squadNumber"] == 33
