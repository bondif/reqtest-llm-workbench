from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {'name':'Test Player','age':30,'team':'Team X'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r1 = client.delete(f'/players/{player_id}')
assert r1.status_code == 200

r2 = client.delete(f'/players/{player_id}')
assert r2.status_code == 404

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

non_existent_id = 999999
r = client.delete(f'/players/{non_existent_id}')
assert r.status_code == 404

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

payload = {'name':'Boundary Player','age':25,'team':'Team Y'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r_del = client.delete(f'/players/{player_id}')
assert r_del.status_code == 200

r_get = client.get(f'/players/{player_id}')
assert r_get.status_code == 404
