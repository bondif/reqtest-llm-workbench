from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/openapi.json')
assert resp.status_code == 200
assert resp.headers['content-type'] == 'application/json'
data = resp.json()
assert data['openapi'] == '3.0.2'
assert isinstance(data['info'], dict)
assert 'title' in data['info']
assert isinstance(data['paths'], dict)


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.post('/openapi.json')
assert resp.status_code == 405
payload = resp.json()
assert payload.get('detail') == 'Method Not Allowed'


from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get('/openapi.json/')
assert resp.status_code == 404
payload = resp.json()
assert payload.get('detail') == 'Not Found'
