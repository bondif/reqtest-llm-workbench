from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    'firstName': 'John',
    'lastName': 'Doe',
    'squadNumber': 1001,
    'position': 'Forward'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r = client.get(f'/players/{player_id}')
assert r.status_code == 200
data = r.json()
assert data['firstName'] == 'John'
assert data['lastName'] == 'Doe'
assert 'firstName' in data
assert 'lastName' in data

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

r = client.get('/players/invalid-uuid')
assert r.status_code == 422

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)

payload = {
    'firstName': 'A',
    'lastName': 'B',
    'squadNumber': 1002,
    'position': 'Midfield'
}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r = client.get(f'/players/{player_id}')
assert r.status_code == 200
data = r.json()
assert data['firstName'] == 'A'
assert data['lastName'] == 'B'
assert len(data['firstName']) == 1
assert len(data['lastName']) == 1
