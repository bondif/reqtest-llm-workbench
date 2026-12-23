from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create player A
resp = client.post("/players", json={"name":"Player A","squadNumber":5})
assert resp.status_code == 201
player_a_id = resp.json()["id"]

# Create player B
resp = client.post("/players", json={"name":"Player B","squadNumber":6})
assert resp.status_code == 201

# Update player A to unique squadNumber 7
resp = client.put(f"/players/{player_a_id}", json={"name":"Player A Updated","squadNumber":7})
assert resp.status_code == 200


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create player A
resp = client.post("/players", json={"name":"Player A","squadNumber":5})
assert resp.status_code == 201
player_a_id = resp.json()["id"]

# Create player B
resp = client.post("/players", json={"name":"Player B","squadNumber":6})
assert resp.status_code == 201

# Update player A to conflicting squadNumber 6
resp = client.put(f"/players/{player_a_id}", json={"name":"Player A Updated","squadNumber":6})
assert resp.status_code == 409


from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Create player A
resp = client.post("/players", json={"name":"Player A","squadNumber":5})
assert resp.status_code == 201
player_a_id = resp.json()["id"]

# Create player B with boundary squadNumber 99
resp = client.post("/players", json={"name":"Player B","squadNumber":99})
assert resp.status_code == 201

# Update player A to conflicting boundary squadNumber 99
resp = client.put(f"/players/{player_a_id}", json={"name":"Player A Updated","squadNumber":99})
assert resp.status_code == 409
