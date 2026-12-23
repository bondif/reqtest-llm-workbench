from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player
payload = {'firstName': 'John', 'lastName': 'Doe'}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']
# get player
r = client.get(f'/players/{player_id}')
assert r.status_code == 200
data = r.json()
assert data['firstName'] == 'John'
assert data['lastName'] == 'Doe'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# use non-existent id
r = client.get('/players/999999')
assert r.status_code == 404
data = r.json()
assert 'firstName' not in data
assert 'lastName' not in data

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with empty names
payload = {'firstName': '', 'lastName': ''}
r = client.post('/players', json=payload)
assert r.status_code == 201
player_id = r.json()['id']
# get player
r = client.get(f'/players/{player_id}')
assert r.status_code == 200
data = r.json()
assert data['firstName'] == ''
assert data['lastName'] == ''
