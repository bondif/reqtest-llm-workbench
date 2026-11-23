from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Ensure clean state: delete any existing players if present
resp = client.get('/players/')
assert resp.status_code == 200
for p in resp.json():
    del_resp = client.delete(f"/players/squadnumber/{p['squadNumber']}")
    assert del_resp.status_code == 204
# Now the table is empty
r = client.get('/players/')
assert r.status_code == 200
assert r.json() == []

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
resp = client.get('/players/invalid')
assert resp.status_code == 404

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
# Ensure empty state
r0 = client.get('/players/')
assert r0.status_code == 200
assert r0.json() == []
# First request after potential cache clear
first = client.get('/players/')
assert first.status_code == 200
assert first.json() == []
assert first.headers.get('X-Cache') == 'MISS'
# Second request should hit cache
second = client.get('/players/')
assert second.status_code == 200
assert second.json() == []
assert second.headers.get('X-Cache') == 'HIT'
