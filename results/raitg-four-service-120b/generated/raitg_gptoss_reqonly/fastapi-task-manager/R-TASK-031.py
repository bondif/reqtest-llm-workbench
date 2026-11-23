from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "Привет 🌍"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
data = resp.json()
assert data["title"] == "Привет 🌍", "Title mismatch"
assert "id" in data, "Response missing task id"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"description": "No title field"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
err = resp.json()
assert any("title" in str(loc) for e in err.get("detail", []) for loc in e.get("loc", [])), "Missing title validation error"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "🧪"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
data = resp.json()
assert data["title"] == "🧪", "Title mismatch for minimum Unicode"
assert "id" in data, "Response missing task id"
