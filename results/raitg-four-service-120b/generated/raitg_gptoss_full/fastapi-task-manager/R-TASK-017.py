from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Task without desc"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["title"] == "Task without desc"
assert data["description"] is None
assert data["completed"] is False
# cleanup
client.delete(f"/tasks/{data['id']}")

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"description": "No title provided"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
assert "title" in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
max_desc = "a" * 500
payload = {"title": "Max desc", "description": max_desc}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert data["description"] == max_desc
client.delete(f"/tasks/{data['id']}")
over_desc = "b" * 501
payload2 = {"title": "Over desc", "description": over_desc}
resp2 = client.post("/tasks/", json=payload2)
assert resp2.status_code == 422
assert "description" in resp2.text
