from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get('/health/')
assert r.status_code == 200

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get('/health')
assert r.status_code == 404

import time
from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
start = time.perf_counter()
r = client.get('/health/')
elapsed = time.perf_counter() - start
assert r.status_code == 200
assert elapsed < 1.0
