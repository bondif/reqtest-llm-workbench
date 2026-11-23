from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.put('/players/1', json={"name":"Alice","age":30})
assert resp.status_code == 200
payload = resp.json()
assert payload.get('name') == "Alice"
assert payload.get('age') == 30

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.put('/players/1')
assert resp.status_code == 422
err = resp.json()
assert isinstance(err, dict)
assert 'detail' in err
# The detail is a list of validation errors; ensure at least one entry
assert isinstance(err['detail'], list)
assert len(err['detail']) > 0

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.put('/players/1', json={})
assert resp.status_code == 422
err = resp.json()
assert isinstance(err, dict)
assert 'detail' in err
assert isinstance(err['detail'], list)
assert len(err['detail']) > 0
