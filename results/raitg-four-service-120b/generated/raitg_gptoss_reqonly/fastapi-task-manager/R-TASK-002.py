from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Sample"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert isinstance(data, dict)
assert data["title"] == "Sample"
assert isinstance(data.get("id"), int)

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post("/tasks/", json={})
assert resp.status_code == 422

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "A"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
assert resp.json()["title"] == "A"
