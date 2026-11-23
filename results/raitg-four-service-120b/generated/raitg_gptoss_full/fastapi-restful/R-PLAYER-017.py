from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
resp = client.get("/openapi.json")
assert resp.status_code == 200
assert resp.headers["content-type"].startswith("application/json")
data = resp.json()
assert data["openapi"] == "3.0.0"
assert data["info"]["title"] == app.title
assert "/players/" in data["paths"]

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
resp = client.post("/openapi.json")
assert resp.status_code == 405
assert resp.json()["detail"] == "Method Not Allowed"

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
resp = client.get("/openapi.json/")
assert resp.status_code == 404
assert resp.json()["detail"] == "Not Found"
