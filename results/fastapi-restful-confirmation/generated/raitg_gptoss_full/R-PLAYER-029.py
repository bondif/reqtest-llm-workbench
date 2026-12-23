from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Create a new player
payload = {"name": "John Doe", "age": 25, "team": "Team A"}
response = client.post("/players", json=payload)
assert response.status_code // 100 == 2
player_id = response.json()["id"]
# First PUT
put_payload = {"name": "John Doe", "age": 26, "team": "Team A"}
resp1 = client.put(f"/players/{player_id}", json=put_payload)
assert resp1.status_code // 100 == 2
# Second PUT identical
resp2 = client.put(f"/players/{player_id}", json=put_payload)
assert resp2.status_code // 100 == 2
# Verify idempotency
assert resp1.json() == resp2.json()

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Create a player
payload = {"name": "Jane Doe", "age": 30, "team": "Team B"}
resp = client.post("/players", json=payload)
assert resp.status_code // 100 == 2
player_id = resp.json()["id"]
# Invalid PUT: missing required field 'name'
invalid_payload = {"age": 31, "team": "Team B"}
resp_invalid = client.put(f"/players/{player_id}", json=invalid_payload)
assert resp_invalid.status_code // 100 == 4

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Create player with minimal values
payload = {"name": "A", "age": 0, "team": "T"}
resp = client.post("/players", json=payload)
assert resp.status_code // 100 == 2
player_id = resp.json()["id"]
# First PUT with same minimal payload
put_payload = {"name": "A", "age": 0, "team": "T"}
resp1 = client.put(f"/players/{player_id}", json=put_payload)
assert resp1.status_code // 100 == 2
# Second PUT identical
resp2 = client.put(f"/players/{player_id}", json=put_payload)
assert resp2.status_code // 100 == 2
# Verify idempotency
assert resp1.json() == resp2.json()
