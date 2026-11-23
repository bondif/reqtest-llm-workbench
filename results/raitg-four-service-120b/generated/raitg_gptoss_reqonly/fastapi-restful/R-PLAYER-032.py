from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a deterministic player
payload = {"name": "Test Player EP", "squadNumber": 7}
post_resp = client.post("/players", json=payload)
assert post_resp.status_code == 201
player = post_resp.json()
assert isinstance(player, dict)
assert "id" in player
player_id = player["id"]
# retrieve the player
get_resp = client.get(f"/players/{player_id}")
assert get_resp.status_code == 200
data = get_resp.json()
assert isinstance(data, dict)
assert data.get("squadNumber") == 7
# cleanup
del_resp = client.delete(f"/players/{player_id}")
assert del_resp.status_code in (200, 204)

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# use a large id that should not exist
missing_id = 999999
resp = client.get(f"/players/{missing_id}")
assert resp.status_code == 404
# ensure payload does not mistakenly include squadNumber
try:
    payload = resp.json()
    assert isinstance(payload, dict)
    assert "squadNumber" not in payload
except ValueError:
    # non‑JSON error body is also acceptable
    assert resp.text != ""

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# lower boundary test for squadNumber
payload = {"name": "Boundary Player", "squadNumber": 1}
post_resp = client.post("/players", json=payload)
assert post_resp.status_code == 201
player = post_resp.json()
assert isinstance(player, dict) and "id" in player
pid = player["id"]
get_resp = client.get(f"/players/{pid}")
assert get_resp.status_code == 200
data = get_resp.json()
assert data.get("squadNumber") == 1
# cleanup
del_resp = client.delete(f"/players/{pid}")
assert del_resp.status_code in (200, 204)
