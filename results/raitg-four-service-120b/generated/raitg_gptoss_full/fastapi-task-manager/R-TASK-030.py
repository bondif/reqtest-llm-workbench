from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

payload = {"title": "Positive Task", "description": "pos", "completed": False}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
data = resp.json()
assert isinstance(data, dict)
assert data["title"] == payload["title"]
assert data["description"] == payload["description"]
assert data["completed"] == payload["completed"]
assert isinstance(data["id"], int)
assert data["id"] > 0
# cleanup
del_resp = client.delete(f"/tasks/{data['id']}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

invalid_payload = {"description": "no title provided"}
resp = client.post("/tasks/", json=invalid_payload)
assert resp.status_code == 422
# FastAPI returns a JSON body with detail list; ensure title field is mentioned
assert "title" in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# First task (no client id)
payload1 = {"title": "First Task", "description": "first", "completed": False}
resp1 = client.post("/tasks/", json=payload1)
assert resp1.status_code == 201
id1 = resp1.json()["id"]
assert isinstance(id1, int)

# Second task (client tries to set id)
payload2 = {"id": 9999, "title": "Second Task", "description": "second", "completed": True}
resp2 = client.post("/tasks/", json=payload2)
assert resp2.status_code == 201
id2 = resp2.json()["id"]
assert isinstance(id2, int)
assert id2 != 9999  # client‑supplied id must be ignored
assert id2 != id1   # ids must be unique
assert id2 > id1    # auto‑increment behavior
# cleanup
client.delete(f"/tasks/{id1}")
client.delete(f"/tasks/{id2}")
