from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/health/')
assert response.status_code == 200
assert response.headers['content-type'].startswith('application/json')
assert response.json() == {"status":"ok"}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.post('/health/')
assert response.status_code == 405

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/health')
assert response.status_code == 200
assert response.json() == {"status":"ok"}
