from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get('/docs')
assert response.status_code == 200
assert response.headers.get('content-type', '').startswith('text/html')
assert 'Swagger UI' in response.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get('/doc')
assert response.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
response = client.get('/docs/')
assert response.status_code == 200
assert 'Swagger UI' in response.text
