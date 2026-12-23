from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Ensure table empty
r = client.get('/players/')
assert r.status_code == 200
players = r.json()
for p in players:
    client.delete(f'/players/{p["id"]}')
# Test again
r = client.get('/players/')
assert r.status_code == 200
assert r.json() == []

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
r = client.post('/players/')
assert r.status_code == 405

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
# Ensure empty
client.get('/players/')
# Create a player
payload = {'name':'John Doe','age':25,'team':'Team A'}
r = client.post('/players/', json=payload)
assert r.status_code == 201
player_id = r.json()['id']
# Get list
r = client.get('/players/')
assert r.status_code == 200
players = r.json()
assert len(players) == 1
assert players[0]['id'] == player_id
# Clean up
client.delete(f'/players/{player_id}')
