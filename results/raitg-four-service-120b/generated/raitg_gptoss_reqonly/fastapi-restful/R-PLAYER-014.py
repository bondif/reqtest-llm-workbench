from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
# create a player (minimal valid payload assumed)
create_resp = client.post('/players', json={"name": "Alice", "team": "A"})
assert create_resp.status_code == 201, f"unexpected status {create_resp.status_code}"
created = create_resp.json()
assert isinstance(created, dict) and isinstance(created.get('id'), int), "response missing integer id"
player_id = created['id']
# delete the player
del_resp = client.delete(f'/players/{player_id}')
assert del_resp.status_code == 204, f"delete returned {del_resp.status_code}"
# verify deletion
get_resp = client.get(f'/players/{player_id}')
assert get_resp.status_code == 404, f"expected 404 after delete, got {get_resp.status_code}"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
# use a large ID that should not exist
nonexistent_id = 999999
resp = client.delete(f'/players/{nonexistent_id}')
assert resp.status_code == 404, f"expected 404 for nonexistent id, got {resp.status_code}"

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
boundary_id = 0
resp = client.delete(f'/players/{boundary_id}')
# FastAPI may return 404 for not found or 422 for validation; accept either exact constant
assert resp.status_code in (404, 422), f"expected 404 or 422 for boundary id, got {resp.status_code}"
