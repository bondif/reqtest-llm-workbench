from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/docs')
assert resp.status_code == 200
assert 'swagger-ui' in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/docs')
assert resp.status_code == 405
# FastAPI returns a JSON body with a "detail" field for 405 errors
assert resp.json() == {"detail": "Method Not Allowed"}

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp_no_slash = client.get('/docs')
resp_slash = client.get('/docs/')
assert resp_no_slash.status_code == 200
assert resp_slash.status_code == 200
# The UI should be identical regardless of trailing slash
assert resp_no_slash.text == resp_slash.text
