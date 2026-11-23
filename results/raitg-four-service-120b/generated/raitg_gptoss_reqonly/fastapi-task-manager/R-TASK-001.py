from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "Positive Task"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert isinstance(data, dict)
assert "id" in data and isinstance(data["id"], int)
assert data["title"] == "Positive Task"
assert data["completed"] is False

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
error = response.json()
assert isinstance(error, dict)
assert any(err.get("loc") == ["body", "title"] for err in error.get("detail", []))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "A"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert isinstance(data, dict)
assert data["title"] == "A"
assert data["completed"] is False
