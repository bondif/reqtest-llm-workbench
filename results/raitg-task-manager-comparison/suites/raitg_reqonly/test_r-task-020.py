from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.get("/docs")
assert r.status_code == 200
assert "text/html" in r.headers["content-type"]
assert "Swagger UI" in r.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.post("/docs")
assert r.status_code == 405

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
r = client.get("/docs/")
assert r.status_code == 200
assert "Swagger UI" in r.text
