from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/1')
assert response.status_code == 200
payload = response.json()
assert isinstance(payload, dict)
assert payload.get('firstName') == 'John'
assert payload.get('lastName') == 'Doe'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/9999')
assert response.status_code == 404
payload = response.json()
assert isinstance(payload, dict)
assert 'firstName' not in payload
assert 'lastName' not in payload

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/players/-1')
assert response.status_code == 422
payload = response.json()
assert isinstance(payload, dict)
# FastAPI returns {'detail': [{...}]} for validation errors
assert any('id' in err.get('loc', []) for err in payload.get('detail', []))
assert 'firstName' not in payload
assert 'lastName' not in payload
