from fastapi.testclient import TestClient
from main import app
import json
client = TestClient(app)
# Ensure clean state
client.delete('/players/squadnumber/42')
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 42,
    "position": "Forward"
}
# Create player
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
assert resp.headers.get('Location') == '/players/squadnumber/42'
created = resp.json()
assert created["firstName"] == "John"
assert created["lastName"] == "Doe"
assert created["squadNumber"] == 42
assert created["position"] == "Forward"
assert isinstance(created["id"], str)
# Retrieve by squad number
resp = client.get('/players/squadnumber/42')
assert resp.status_code == 200
retrieved = resp.json()
assert retrieved == created
# Clean up
client.delete('/players/squadnumber/42')

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Ensure player does not exist
client.delete('/players/squadnumber/9999')
resp = client.get('/players/squadnumber/9999')
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Clean any leftovers
client.delete('/players/squadnumber/0')
payload = {
    "firstName": "Zero",
    "lastName": "Hero",
    "squadNumber": 0,
    "position": "Goalkeeper"
}
# Create player with squad_number 0
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["squadNumber"] == 0
# Retrieve by 0
resp = client.get('/players/squadnumber/0')
assert resp.status_code == 200
assert resp.json() == created
# Retrieve by -1 (boundary outside valid domain)
resp = client.get('/players/squadnumber/-1')
assert resp.status_code == 404
# Clean up
client.delete('/players/squadnumber/0')
