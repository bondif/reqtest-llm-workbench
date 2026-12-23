from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload = {'name': 'TestPlayer_Positive'}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player_id = r.json()['id']

r = client.get('/players/')
assert r.status_code == 200
players = r.json()
found = next((p for p in players if p['id'] == player_id), None)
assert found is not None
ids = [p['id'] for p in players]
assert ids == sorted(ids)

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

r = client.delete('/players/')
assert r.status_code == 405

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

payload1 = {'name': 'BoundaryPlayer1'}
payload2 = {'name': 'BoundaryPlayer2'}

r1 = client.post('/players/', json=payload1)
assert r1.status_code == 201
id1 = r1.json()['id']

r2 = client.post('/players/', json=payload2)
assert r2.status_code == 201
id2 = r2.json()['id']

r = client.get('/players/')
assert r.status_code == 200
players = r.json()

created = [p for p in players if p['id'] in (id1, id2)]
assert len(created) == 2
ids = [p['id'] for p in created]
assert ids == sorted(ids)
