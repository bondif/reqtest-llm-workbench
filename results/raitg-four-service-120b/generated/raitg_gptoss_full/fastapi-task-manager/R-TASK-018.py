from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
response = client.get("/")
assert response.status_code == 200
expected = {"message": "Welcome to Task Manager API", "docs": "/docs", "version": "1.0.0"}
assert response.json() == expected

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
response = client.post("/", json={})
assert response.status_code == 405
assert response.json()["detail"] == "Method Not Allowed"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
response = client.get("/")
# Boundary: lower bound of successful 2xx range
assert response.status_code == 200
payload = response.json()
assert payload["version"] == "1.0.0"
assert payload["docs"] == "/docs"
