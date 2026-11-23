from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# create a player
create_resp = client.post("/players", json={"name": "Alice", "team": "TeamX"})
assert create_resp.status_code == 201
pid = create_resp.json()["id"]
assert isinstance(pid, int)
# first delete
del_resp = client.delete(f"/players/{pid}")
assert del_resp.status_code == 200

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
nonexistent_id = 999999
resp = client.delete(f"/players/{nonexistent_id}")
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# create player
c = client.post("/players", json={"name": "Bob", "team": "TeamY"})
assert c.status_code == 201
pid = c.json()["id"]
assert isinstance(pid, int)
# first delete
r1 = client.delete(f"/players/{pid}")
assert r1.status_code == 200
# second delete – boundary condition
r2 = client.delete(f"/players/{pid}")
assert r2.status_code == 404
