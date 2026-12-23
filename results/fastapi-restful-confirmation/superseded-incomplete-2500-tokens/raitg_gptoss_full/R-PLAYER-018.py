from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
r = client.get("/docs")
assert r.status_code == 200
assert "Swagger UI" in r.text
assert "python-samples-fastapi-restful" in r.text

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
r = client.post("/docs")
assert r.status_code == 405
assert "Method Not Allowed" in r.text

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
r = client.get("/docs")
assert r.status_code == 200
assert r.headers["content-type"] == "text/html; charset=utf-8"
assert "python-samples-fastapi-restful" in r.text
