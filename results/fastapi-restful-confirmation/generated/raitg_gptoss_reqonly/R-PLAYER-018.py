from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get('/docs')
assert r.status_code == 200
assert r.headers['content-type'] == 'text/html; charset=utf-8'
assert 'Swagger UI' in r.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.post('/docs')
assert r.status_code == 405
assert r.headers['content-type'] == 'text/html; charset=utf-8'
assert 'Method Not Allowed' in r.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get('/docs')
assert r.status_code == 200
assert r.headers['content-type'] == 'text/html; charset=utf-8'
assert 'Swagger UI' in r.text
assert 'OpenAPI' in r.text
