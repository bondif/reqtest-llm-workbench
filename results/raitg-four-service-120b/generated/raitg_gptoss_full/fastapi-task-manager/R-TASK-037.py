from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

payload = {"title": "   Trimmed Title   ", "description": "desc", "completed": False}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == "Trimmed Title"
assert data["description"] == "desc"
assert data["completed"] is False
assert isinstance(data["id"], int)
assert "created_at" in data

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

payload = {"title": "    ", "description": "desc"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 422
err = response.json()
assert any("title" in e.get("loc", []) for e in err.get("detail", []))

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

base = "a" * 100
payload = {"title": f"  {base}  ", "description": "max length test"}
response = client.post("/tasks/", json=payload)
assert response.status_code == 201
data = response.json()
assert data["title"] == base
assert len(data["title"]) == 100
