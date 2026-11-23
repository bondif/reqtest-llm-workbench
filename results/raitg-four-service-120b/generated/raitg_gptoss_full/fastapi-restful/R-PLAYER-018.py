from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.get('/docs')
assert response.status_code == 200
assert response.headers.get('content-type', '').startswith('text/html')
assert '<title>python-samples-fastapi-restful</title>' in response.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.post('/docs')
assert response.status_code == 405

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp1 = client.get('/docs')
resp2 = client.get('/docs/')
assert resp1.status_code == 200
assert resp2.status_code == 200
assert resp1.text == resp2.text
