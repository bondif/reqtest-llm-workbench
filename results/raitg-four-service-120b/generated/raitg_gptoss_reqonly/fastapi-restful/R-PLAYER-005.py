from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Retrieve existing players
list_resp = client.get('/players')
assert list_resp.status_code == 200
players = list_resp.json()
assert isinstance(players, list) and len(players) > 0
first = players[0]
assert 'squadNumber' in first
valid = first['squadNumber']
# Request by valid squadNumber
resp = client.get(f'/players/squadNumber/{valid}')
assert resp.status_code == 200
payload = resp.json()
assert isinstance(payload, dict)
assert payload.get('squadNumber') == valid

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Find a number guaranteed not to exist
list_resp = client.get('/players')
assert list_resp.status_code == 200
players = list_resp.json()
existing = {p.get('squadNumber') for p in players if isinstance(p, dict)}
max_existing = max(existing) if existing else 0
unknown = max_existing + 1000
resp = client.get(f'/players/squadNumber/{unknown}')
assert resp.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/players/squadNumber/0')
assert resp.status_code == 404
