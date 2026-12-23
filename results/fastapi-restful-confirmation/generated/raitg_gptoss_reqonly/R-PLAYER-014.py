from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

# create player
resp = client.post('/players', json={'name':'Test Player','age':25})
assert resp.status_code == 201
player_id = resp.json()['id']

# delete
del_resp = client.delete(f'/players/{player_id}')
assert del_resp.status_code == 204

# verify deletion
get_resp = client.get(f'/players/{player_id}')
assert get_resp.status_code == 404

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

non_id = 999999
resp = client.delete(f'/players/{non_id}')
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

# create player
resp = client.post('/players', json={'name':'Boundary Player','age':30})
assert resp.status_code == 201
pid = resp.json()['id']

# first delete
del_resp = client.delete(f'/players/{pid}')
assert del_resp.status_code == 204

# second delete
del_again = client.delete(f'/players/{pid}')
assert del_again.status_code == 404
