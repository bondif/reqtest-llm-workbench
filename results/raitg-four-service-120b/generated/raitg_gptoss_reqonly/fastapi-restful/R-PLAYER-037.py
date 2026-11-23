from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/squadNumber/10')
assert response.status_code == 200
json_body = response.json()
assert isinstance(json_body, list)
if json_body:
    for item in json_body:
        assert isinstance(item, dict)
        assert item.get('squadNumber') == 10

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/squadNumber/abc')
assert response.status_code == 422
json_body = response.json()
assert isinstance(json_body, dict)
assert 'detail' in json_body

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/squadNumber/0.0')
assert response.status_code == 422
json_body = response.json()
assert isinstance(json_body, dict)
assert 'detail' in json_body
