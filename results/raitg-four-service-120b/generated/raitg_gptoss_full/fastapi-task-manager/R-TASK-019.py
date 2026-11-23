from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
response = client.get('/openapi.json')
assert response.status_code == 200
schema = response.json()
assert isinstance(schema, dict)
assert schema.get('openapi', '').startswith('3.')
assert schema['info']['title'] == 'Task Manager API'
assert schema['info']['version'] == '1.0.0'

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
response = client.post('/openapi.json')
assert response.status_code == 405

from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
schema = client.get('/openapi.json').json()
params = schema['paths']['/tasks/']['get']['parameters']
limit_param = next(p for p in params if p['name'] == 'limit')
assert limit_param['schema']['minimum'] == 1
assert limit_param['schema']['maximum'] == 1000
