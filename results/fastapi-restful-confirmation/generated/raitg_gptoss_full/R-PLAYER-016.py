from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get("/health/")
assert r.status_code == 200
assert r.json() == {"status":"ok"}

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.post("/health/")
assert r.status_code == 405

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get("/health")
assert r.status_code == 404
