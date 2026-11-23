from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
player_id = "player-idempotent-1"
payload = {"name": "Alice", "age": 30, "team": "Eagles"}

# first PUT
resp1 = client.put(f"/players/{player_id}", json=payload)
assert resp1.status_code == 200
assert resp1.json() == {"playerId": player_id, **payload}

# repeat identical PUT
resp2 = client.put(f"/players/{player_id}", json=payload)
assert resp2.status_code == 200
assert resp2.json() == {"playerId": player_id, **payload}

# GET to verify terminal state
resp_get = client.get(f"/players/{player_id}")
assert resp_get.status_code == 200
assert resp_get.json() == {"playerId": player_id, **payload}

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
player_id = "player-invalid-1"
payload = {"age": 25, "team": "Falcons"}  # 'name' omitted

resp = client.put(f"/players/{player_id}", json=payload)
assert resp.status_code == 422
details = resp.json().get("detail", [])
assert any("name" in str(item).lower() for item in details)

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
player_id = "player-boundary-1"
payload = {"name": "Bob", "age": 120, "team": "Lions"}

resp = client.put(f"/players/{player_id}", json=payload)
assert resp.status_code == 200
assert resp.json() == {"playerId": player_id, **payload}

resp_get = client.get(f"/players/{player_id}")
assert resp_get.status_code == 200
assert resp_get.json() == {"playerId": player_id, **payload}
