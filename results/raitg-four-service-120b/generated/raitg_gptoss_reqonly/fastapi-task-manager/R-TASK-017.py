from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "Sample Task"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == "Sample Task"
assert "description" not in data

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {}  # missing required title
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
err = resp.json()
assert isinstance(err, dict)
assert "detail" in err
first = err["detail"][0]
assert first["loc"][-1] == "title"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
payload = {"title": "Boundary Task", "description": ""}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == "Boundary Task"
assert data["description"] == ""
