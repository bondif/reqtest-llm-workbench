from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/openapi.json')
assert resp.status_code == 200
payload = resp.json()
assert payload['openapi'] == '3.0.2'
assert payload['info']['title'] == 'FastAPI'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/openapi.json')
assert resp.status_code == 405

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
base = client.get('/openapi.json')
extra = client.get('/openapi.json?debug=true')
assert base.status_code == 200
assert extra.status_code == 200
assert base.json() == extra.json()
