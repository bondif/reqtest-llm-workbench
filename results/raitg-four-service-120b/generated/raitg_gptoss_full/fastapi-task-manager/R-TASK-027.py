from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
create_payload = {"title": "Init", "description": "First", "completed": False}
resp = client.post("/tasks/", json=create_payload)
assert resp.status_code == 201
task = resp.json()
task_id = task["id"]

# first update
update_payload = {"title": "Updated", "description": "Again", "completed": True}
resp1 = client.put(f"/tasks/{task_id}", json=update_payload)
assert resp1.status_code == 200
json1 = resp1.json()
# second update with identical body
resp2 = client.put(f"/tasks/{task_id}", json=update_payload)
assert resp2.status_code == 200
json2 = resp2.json()
# idempotency: responses must be exactly equal
assert json1 == json2

# cleanup
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 204

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

payload = {"title": "Missing", "description": "No task", "completed": False}
resp = client.put("/tasks/99999", json=payload)
assert resp.status_code == 404
error = resp.json()
assert "detail" in error
assert "not found" in error["detail"]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a simple task to obtain an ID
base = {"title": "x", "description": "y", "completed": False}
resp = client.post("/tasks/", json=base)
assert resp.status_code == 201
task_id = resp.json()["id"]

max_title = "a" * 100
max_desc = "b" * 500
payload = {"title": max_title, "description": max_desc, "completed": True}
# first update at boundary values
r1 = client.put(f"/tasks/{task_id}", json=payload)
assert r1.status_code == 200
j1 = r1.json()
assert j1["title"] == max_title
assert len(j1["title"]) == 100
assert j1["description"] == max_desc
assert len(j1["description"]) == 500
# repeat update to test idempotency at boundary
r2 = client.put(f"/tasks/{task_id}", json=payload)
assert r2.status_code == 200
assert r2.json() == j1
# cleanup
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 204
