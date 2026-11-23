from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "John Doe", "age": 25, "team": "Eagles"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["name"] == "John Doe"
assert data["age"] == 25
assert data["team"] == "Eagles"
assert isinstance(data.get("id"), int)

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Jane", "age": 30}
resp = client.post("/players/", json=payload)
assert resp.status_code == 422
assert "team" in resp.text

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
payload = {"name": "Baby", "age": 0, "team": "Kids"}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert resp.json()["age"] == 0
