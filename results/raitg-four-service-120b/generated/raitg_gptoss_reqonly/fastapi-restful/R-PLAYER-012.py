from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player (valid equivalence class)
create_resp = client.post('/players', json={"name": "Alice", "team": "Lions"})
assert create_resp.status_code == 201
player = create_resp.json()
assert isinstance(player, dict) and 'id' in player
pid = player['id']
# update the same player
update_payload = {"name": "Alice Updated", "team": "Tigers"}
put_resp = client.put(f'/players/{pid}', json=update_payload)
assert put_resp.status_code == 200
updated = put_resp.json()
assert updated == {"id": pid, "name": "Alice Updated", "team": "Tigers"}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# use a deliberately non‑existent ID far beyond any generated ID
nonexistent_id = 999999
payload = {"name": "Ghost", "team": "Phantoms"}
resp = client.put(f'/players/{nonexistent_id}', json=payload)
assert resp.status_code == 404
# optional: verify error detail if the API returns JSON
if resp.headers.get('content-type') == 'application/json':
    err = resp.json()
    assert isinstance(err, dict)
    assert err.get('detail') == 'Player not found'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# boundary value just below the smallest valid positive ID (assuming IDs start at 1)
boundary_id = 0
payload = {"name": "Boundary", "team": "Edge"}
resp = client.put(f'/players/{boundary_id}', json=payload)
assert resp.status_code == 404
# ensure the same constant 404 is used in the assertion (mutation‑resilience)
assert resp.status_code == 404
