from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/tasks/', params={'skip': 5})
assert resp.status_code == 200
assert resp.headers.get('content-type', '').startswith('application/json')
payload = resp.json()
assert isinstance(payload, list)


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/tasks/', params={'skip': -1})
assert resp.status_code == 422
assert resp.headers.get('content-type', '').startswith('application/json')
json_body = resp.json()
assert isinstance(json_body, dict)
assert 'detail' in json_body


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/tasks/', params={'skip': 0})
assert resp.status_code == 200
assert resp.headers.get('content-type', '').startswith('application/json')
payload = resp.json()
assert isinstance(payload, list)
