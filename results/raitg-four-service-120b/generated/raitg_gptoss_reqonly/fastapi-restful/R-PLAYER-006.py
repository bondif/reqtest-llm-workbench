from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)
payload = {
    "name": f"TestPlayer-{uuid.uuid4()}",
    "age": 27,
    "team": "Falcons"
}
resp = client.post("/players/", json=payload)
assert resp.status_code == 201
assert "Location" in resp.headers
assert resp.headers["Location"].startswith("/players/")

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
bad_payload = {"age": 30, "team": "Falcons"}
resp = client.post("/players/", json=bad_payload)
assert resp.status_code == 422
detail = resp.json().get("detail", [])
assert any("name" in str(item) for item in detail)

from fastapi.testclient import TestClient
from main import app
import uuid

client = TestClient(app)
# Assuming only 'name' is required
min_payload = {"name": f"B-{uuid.uuid4()}"}
resp = client.post("/players/", json=min_payload)
assert resp.status_code == 201
assert "Location" in resp.headers
assert resp.headers["Location"].startswith("/players/")
