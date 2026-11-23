from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
for i in range(10):
    resp = client.get('/tasks')
    assert resp.status_code == 200, f'iteration {i} got {resp.status_code}'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
for i in range(60):
    resp = client.get('/tasks')
    assert resp.status_code == 200, f'iteration {i} got {resp.status_code}'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
for i in range(61):
    resp = client.get('/tasks')
    if i < 60:
        assert resp.status_code == 200, f'i={i} expected 200 got {resp.status_code}'
    else:
        assert resp.status_code == 429, f'i={i} expected 429 got {resp.status_code}'
