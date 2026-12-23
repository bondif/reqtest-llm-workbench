from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
value = 42
response = client.get(f'/players/squadNumber/{value}')
assert 200 <= response.status_code < 300

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
value = 'abc'
response = client.get(f'/players/squadNumber/{value}')
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
value = 2147483647
response = client.get(f'/players/squadNumber/{value}')
assert 200 <= response.status_code < 300
