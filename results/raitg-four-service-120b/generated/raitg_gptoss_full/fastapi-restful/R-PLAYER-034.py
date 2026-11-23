from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"John","lastName":"Doe","squadNumber":10,"position":"Forward"}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
player_id = data["id"]
assert data["position"] == "Forward"
r2 = client.get(f'/players/{player_id}')
assert r2.status_code == 200
data2 = r2.json()
assert "position" in data2
assert data2["position"] == "Forward"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
non_existent_id = "00000000-0000-0000-0000-000000000000"
r = client.get(f'/players/{non_existent_id}')
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName":"Alice","lastName":"Smith","squadNumber":1,"position":"Goalkeeper"}
r = client.post('/players/', json=payload)
assert r.status_code == 201
data = r.json()
player_id = data["id"]
assert data["position"] == "Goalkeeper"
r2 = client.get(f'/players/{player_id}')
assert r2.status_code == 200
data2 = r2.json()
assert "position" in data2
assert data2["position"] == "Goalkeeper"
