from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.get("/openapi.json")
assert r.status_code == 200
assert r.headers["content-type"] == "application/json"
data = r.json()
assert "openapi" in data
assert data["openapi"].startswith("3.")
assert data["info"]["version"] == "1.0.0"
assert "/tasks/" in data["paths"]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.post("/openapi.json")
assert r.status_code == 405
assert "Method Not Allowed" in r.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.get("/openapi.json")
data = r.json()
assert data["openapi"] == "3.0.2"
