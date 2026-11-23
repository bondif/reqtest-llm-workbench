from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.get('/tasks/?limit=10')
assert resp.status_code == 200
data = resp.json()
assert isinstance(data, list)
assert len(data) <= 10

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.get('/tasks/?limit=101')
assert resp.status_code == 422
err = resp.json()
assert isinstance(err, dict)
assert 'detail' in err
assert any('limit' in str(item).lower() for item in err['detail'])

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
resp = client.get('/tasks/?limit=100')
assert resp.status_code == 200
data = resp.json()
assert isinstance(data, list)
assert len(data) <= 100
