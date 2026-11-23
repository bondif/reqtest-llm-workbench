from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get('/openapi.json')
assert response.status_code == 200
spec = response.json()
assert 'components' in spec
assert 'schemas' in spec['components']
assert set(spec['components']['schemas'].keys()) == {'TaskCreate','TaskUpdate','Task'}

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.post('/openapi.json')
assert response.status_code == 405

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/openapi.json')
assert resp.status_code == 200
schemas = resp.json()['components']['schemas']
assert len(schemas) == 3
assert set(schemas.keys()) == {'TaskCreate','TaskUpdate','Task'}
