from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players')
assert response.status_code == 200
assert response.headers['content-type'] == 'application/json'
assert isinstance(response.json(), (list, dict))

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/999999')
assert response.status_code == 404
assert response.headers['content-type'] == 'application/json'
payload = response.json()
assert isinstance(payload, dict)
assert 'detail' in payload

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players?limit=1')
assert response.status_code == 200
assert response.headers['content-type'] == 'application/json'
data = response.json()
assert isinstance(data, list)
assert len(data) <= 1
