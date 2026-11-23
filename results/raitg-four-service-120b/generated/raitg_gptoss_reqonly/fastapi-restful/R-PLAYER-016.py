from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get("/health/")
assert resp.status_code == 200
assert resp.json() == {"status":"ok"}

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.post("/health/")
assert resp.status_code == 405

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
resp = client.get("/health")
assert resp.status_code == 200
assert resp.json() == {"status":"ok"}
