from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/docs')
assert response.status_code == 200
assert 'text/html' in response.headers.get('content-type', '')
assert 'Swagger UI' in response.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.post('/docs')
assert response.status_code == 405
assert response.headers.get('allow') == 'GET'

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/docs/')
assert response.status_code == 404
assert response.headers.get('content-type', '').startswith('application/json')
assert response.json().get('detail') == 'Not Found'
