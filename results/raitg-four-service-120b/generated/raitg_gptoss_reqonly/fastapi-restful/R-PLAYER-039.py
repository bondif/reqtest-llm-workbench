from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get('/health/')
assert r.status_code == 200
assert r.headers['content-type'].startswith('application/json')

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.post('/health/')
assert r.status_code == 405

import time
from main import app
from fastapi.testclient import TestClient
start = time.time()
client = TestClient(app)
client.get('/health/')
elapsed = time.time() - start
assert elapsed < 1.0
assert elapsed >= 0.0
