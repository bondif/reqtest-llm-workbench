from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/health/")
assert r.status_code == 200
assert r.json() == {\\"status\\":\\"ok\\"}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.post("/health/")
assert r.status_code == 405

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/health")
assert r.status_code == 307
assert r.headers['location'].endswith('/health/')
