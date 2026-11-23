from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
resp = client.post('/tasks', json={"title": "orig", "description": "d"})
assert resp.status_code == 201
orig = resp.json()
orig_id = orig["id"]
# update with mismatched id in body
upd = {"id": orig_id + 999, "title": "updated"}
resp = client.put(f'/tasks/{orig_id}', json=upd)
assert resp.status_code == 200
data = resp.json()
assert data["id"] == orig_id
assert data["title"] == "updated"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/tasks', json={"title": "t", "description": "d"})
assert resp.status_code == 201
task_id = resp.json()["id"]
# send invalid type for completed
bad = {"completed": "yes"}
resp = client.put(f'/tasks/{task_id}', json=bad)
assert resp.status_code == 422
assert "value is not a valid boolean" in resp.text

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/tasks', json={"title": "b", "description": "d"})
assert resp.status_code == 201
tid = resp.json()["id"]
upd = {"id": None, "title": "nullid"}
resp = client.put(f'/tasks/{tid}', json=upd)
assert resp.status_code == 200
data = resp.json()
assert data["id"] == tid
assert data["title"] == "nullid"
