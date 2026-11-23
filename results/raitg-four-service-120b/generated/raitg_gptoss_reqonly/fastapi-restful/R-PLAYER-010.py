from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player
create_resp = client.post('/players', json={"name":"Alice","team":"A","position":"Forward"})
assert create_resp.status_code == 201
player = create_resp.json()
pid = player['id']
# update player with matching id and new name
update_resp = client.put(f'/players/{pid}', json={"id": pid, "name":"Alice Updated","team":"A","position":"Forward"})
assert update_resp.status_code == 204
assert update_resp.content == b""
# verify update persisted
get_resp = client.get(f'/players/{pid}')
assert get_resp.status_code == 200
assert get_resp.json()['name'] == 'Alice Updated'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player
create_resp = client.post('/players', json={"name":"Bob","team":"B","position":"Guard"})
assert create_resp.status_code == 201
pid = create_resp.json()['id']
# attempt update with mismatched id in payload
bad_id = pid + 1
update_resp = client.put(f'/players/{pid}', json={"id": bad_id, "name":"Bob","team":"B","position":"Guard"})
assert update_resp.status_code == 400

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create a player
create_resp = client.post('/players', json={"name":"Carol","team":"C","position":"Center"})
assert create_resp.status_code == 201
player = create_resp.json()
pid = player['id']
payload = {"id": pid, "name":"Carol","team":"C","position":"Center"}
# first no‑change update
resp1 = client.put(f'/players/{pid}', json=payload)
assert resp1.status_code == 204
assert resp1.content == b""
# second identical update (idempotent check)
resp2 = client.put(f'/players/{pid}', json=payload)
assert resp2.status_code == 204
assert resp2.content == b""
