from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"title": "Sample Task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert "id" in data
assert data["title"] == payload["title"]

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
payload = {"title": "A"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == payload["title"]
