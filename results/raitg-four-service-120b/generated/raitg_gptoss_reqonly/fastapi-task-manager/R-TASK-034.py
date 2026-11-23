from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

r1 = client.post("/tasks/", json={"title": "first"})
assert r1.status_code == 201
id1 = r1.json()["id"]
assert isinstance(id1, int)

r2 = client.post("/tasks/", json={"title": "second"})
assert r2.status_code == 201
id2 = r2.json()["id"]
assert isinstance(id2, int)
assert id2 == id1 + 1

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

r = client.post("/tasks/", json={})
assert r.status_code == 422
body = r.json()
assert isinstance(body, dict)
assert "detail" in body
assert "id" not in body

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

r = client.post("/tasks/", json={"title": "initial"})
assert r.status_code == 201
payload = r.json()
assert isinstance(payload, dict)
assert "id" in payload
assert payload["id"] == 1
