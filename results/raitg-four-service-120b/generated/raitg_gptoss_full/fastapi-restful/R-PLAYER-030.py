from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# create player with required fields (camelCase aliases)
payload = {"firstName": "John", "lastName": "Doe", "squadNumber": 10, "position": "Forward"}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201, f'expected 201, got {resp.status_code}'
# first delete – should succeed
first_del = client.delete('/players/squadnumber/10')
assert first_del.status_code == 204, f'expected 204, got {first_del.status_code}'
# second delete – should be idempotent and return 404
second_del = client.delete('/players/squadnumber/10')
assert second_del.status_code == 404, f'expected 404, got {second_del.status_code}'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.delete('/players/squadnumber/20')
assert resp.status_code == 404, f'expected 404, got {resp.status_code}'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.delete('/players/squadnumber/0')
assert resp.status_code == 404, f'expected 404, got {resp.status_code}'
