from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# POST a valid task
payload = {"title": "Write report", "description": "Quarterly financial report"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
json_resp = resp.json()
assert json_resp["title"] == payload["title"]
assert json_resp["description"] == payload["description"]
task_id = json_resp["id"]
# GET the collection and verify persistence
resp2 = client.get("/tasks/")
assert resp2.status_code == 200
tasks = resp2.json()
matching = [t for t in tasks if t.get("id") == task_id]
assert len(matching) == 1
assert matching[0]["title"] == payload["title"]
assert matching[0]["description"] == payload["description"]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# POST without required title
payload = {"description": "No title provided"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 422
# FastAPI validation errors include the field name in the response text
assert "title" in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Minimal valid title (length 1)
payload = {"title": "A", "description": "single‑char title"}
resp = client.post("/tasks/", json=payload)
assert resp.status_code == 201
json_resp = resp.json()
assert json_resp["title"] == "A"
task_id = json_resp["id"]
# Verify persistence via collection GET
resp2 = client.get("/tasks/")
assert resp2.status_code == 200
tasks = resp2.json()
found = [t for t in tasks if t.get("id") == task_id]
assert len(found) == 1
assert found[0]["title"] == "A"
assert found[0]["description"] == "single‑char title"
