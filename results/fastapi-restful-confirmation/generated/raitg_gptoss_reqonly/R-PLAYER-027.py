from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "John Doe", "age": 30}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert "Location" in r.headers
location = r.headers["Location"]
body = r.json()
assert body["id"] == int(location.split("/")[-1])
assert location == f"/players/{body['id']}"

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"age": 25}
r = client.post("/players/", json=payload)
assert r.status_code == 400

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Alice", "age": 22}
r = client.post("/players/", json=payload)
assert r.status_code == 201
body = r.json()
assert body["id"] > 0
location = r.headers["Location"]
assert location == f"/players/{body['id']}"
