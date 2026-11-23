from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Alice", "team": "TeamA", "age": 23}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
assert 'Location' in resp.headers
loc = resp.headers['Location']
assert loc.startswith('/players/')
# The location should contain the new id after the slash
assert loc[len('/players/'):] != ''
# Verify response body echoes the created entity (id may be generated)
body = resp.json()
assert body.get('name') == "Alice"
assert body.get('team') == "TeamA"
assert isinstance(body.get('id'), (int, str))


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Omit the required 'name' field
payload = {"team": "TeamB", "age": 30}
resp = client.post('/players/', json=payload)
assert resp.status_code == 422
assert 'Location' not in resp.headers
# The error detail should mention the missing field
assert any('name' in str(err) for err in resp.json().get('detail', []))


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
# Only the required field 'name' is provided
payload = {"name": "B"}
resp = client.post('/players/', json=payload)
assert resp.status_code == 201
assert 'Location' in resp.headers
loc = resp.headers['Location']
assert loc.startswith('/players/')
assert loc[len('/players/'):] != ''
body = resp.json()
assert body.get('name') == "B"
# No unexpected keys should appear beyond those the API defines (id and name)
expected_keys = {'id', 'name'}
assert set(body.keys()) == expected_keys
