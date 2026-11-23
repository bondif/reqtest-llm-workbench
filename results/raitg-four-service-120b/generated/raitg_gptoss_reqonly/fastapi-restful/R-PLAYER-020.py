from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# create a baseline player
create_payload = {"name": "Alice", "team": "Lions", "age": 25}
r_create = client.post("/players", json=create_payload)
assert r_create.status_code == 201
created = r_create.json()
pid = created["id"]
assert created == {"id": pid, **create_payload}
# perform the update
update_payload = {"name": "Alice Updated", "team": "Lions", "age": 26}
r_update = client.put(f"/players/{pid}", json=update_payload)
assert r_update.status_code == 200
assert r_update.json() == {"id": pid, **update_payload}
# verify persistence via GET
r_get = client.get(f"/players/{pid}")
assert r_get.status_code == 200
assert r_get.json() == {"id": pid, **update_payload}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

nonexistent_id = 999999
payload = {"name": "Ghost", "team": "Phantoms", "age": 30}
r = client.put(f"/players/{nonexistent_id}", json=payload)
assert r.status_code == 404
expected_body = {"detail": f"Player {nonexistent_id} not found"}
assert r.json() == expected_body

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

# create a player to obtain a known good ID
base = {"name": "Bob", "team": "Bears", "age": 22}
r_create = client.post("/players", json=base)
assert r_create.status_code == 201
player = r_create.json()
valid_id = player["id"]
# boundary case: ID = 0 (assumed invalid)
bad_payload = {"name": "Bob Zero", "team": "Bears", "age": 23}
r_bad = client.put("/players/0", json=bad_payload)
assert r_bad.status_code in (400, 404)
# valid update should succeed
good_payload = {"name": "Bob Updated", "team": "Bears", "age": 23}
r_good = client.put(f"/players/{valid_id}", json=good_payload)
assert r_good.status_code == 200
assert r_good.json() == {"id": valid_id, **good_payload}
