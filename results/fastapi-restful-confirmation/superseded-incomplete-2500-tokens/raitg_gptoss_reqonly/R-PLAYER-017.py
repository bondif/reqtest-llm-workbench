from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/openapi.json")
assert r.status_code == 200
assert r.headers["content-type"].startswith("application/json")
data = r.json()
assert isinstance(data, dict)
assert "openapi" in data
assert data["openapi"].startswith("3.")

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/openapi.json/extra")
assert r.status_code == 404

from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
r = client.get("/openapi.json/")
assert r.status_code == 200
assert r.headers["content-type"].startswith("application/json")
data = r.json()
assert isinstance(data, dict)
assert "openapi" in data
assert data["openapi"].startswith("3.")
