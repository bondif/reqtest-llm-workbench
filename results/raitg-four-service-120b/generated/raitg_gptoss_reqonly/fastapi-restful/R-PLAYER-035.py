from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"id": 123}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.json().get("id") == 123

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"id": "not-an-int"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"id": 1.5}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
