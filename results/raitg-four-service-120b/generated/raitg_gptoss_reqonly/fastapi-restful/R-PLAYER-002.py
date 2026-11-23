from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/1')
assert response.status_code == 200
expected = {"id": 1, "name": "John Doe", "team": "Team A"}
assert response.json() == expected

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/9999')
assert response.status_code == 404
json_body = response.json()
assert isinstance(json_body, dict)
assert json_body.get('detail') == 'Player not found'

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
response = client.get('/players/0')
assert response.status_code in (400, 422)
json_body = response.json()
assert isinstance(json_body, dict)
assert '0' in str(json_body.get('detail', ''))
