from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"id": 1001, "name": "Test Player"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert r.json()["id"] == 1001

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"id": "abc", "name": "Test Player"}
r = client.post("/players/", json=payload)
assert r.status_code == 422

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
payload = {"id": 0, "name": "Boundary Player"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert r.json()["id"] == 0
