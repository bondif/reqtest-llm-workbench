from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"name":"John Doe","age":25,"team":"Team A"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
assert "Location" in r.headers
assert r.headers["Location"].startswith("/players/")
data = r.json()
assert data["name"] == payload["name"]
assert data["age"] == payload["age"]
assert data["team"] == payload["team"]

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
payload = {"age":25,"team":"Team A"}  # missing name
r = client.post("/players/", json=payload)
assert r.status_code == 422
assert "detail" in r.json()

from app import app
from fastapi.testclient import TestClient
client = TestClient(app)
name = "a"*50
payload = {"name":name,"age":30,"team":"Team B"}
r = client.post("/players/", json=payload)
assert r.status_code == 201
data = r.json()
assert data["name"] == name
assert len(data["name"]) == 50
