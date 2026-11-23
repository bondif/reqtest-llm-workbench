from fastapi.testclient import TestClient
from main import app
import json
client = TestClient(app)
payload = {
    "firstName": "John",
    "lastName": "Doe",
    "squadNumber": 12345,
    "position": "Forward"
}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
ct = resp.headers.get('content-type', '')
assert ct.split(';')[0] == 'application/json'
body = resp.json()
assert isinstance(body, dict)
assert 'id' in body and isinstance(body['id'], str)
assert body.get('squadNumber') == 12345
# cleanup
client.delete(f"/players/squadnumber/{payload['squadNumber']}")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"firstName": "Alice","lastName": "Smith","squadNumber": 54321,"position": "Midfielder"}
# create
c = client.post('/players/', json=payload)
assert c.status_code == 201
# delete
d = client.delete(f"/players/squadnumber/{payload['squadNumber']}")
assert d.status_code == 204
# get all
r = client.get('/players/')
assert r.status_code == 200
ct = r.headers.get('content-type', '')
assert ct.split(';')[0] == 'application/json'
assert r.json() == []

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
nonexistent = 99999
resp = client.get(f'/players/squadnumber/{nonexistent}')
assert resp.status_code == 404
ct = resp.headers.get('content-type', '')
assert ct.split(';')[0] == 'application/json'
body = resp.json()
assert isinstance(body, dict)
assert 'detail' in body
