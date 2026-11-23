from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
resp = client.post("/tasks", json={"title": "t1", "description": "d1"})
assert resp.status_code == 200
task_id = resp.json()["id"]
# delete the task
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 200
# verify deletion
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

invalid_id = -1
resp = client.delete(f"/tasks/{invalid_id}")
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
r = client.post("/tasks", json={"title": "t2", "description": "d2"})
assert r.status_code == 200
 tid = r.json()["id"]
# first delete succeeds
first = client.delete(f"/tasks/{tid}")
assert first.status_code == 200
# second delete should fail (boundary state)
second = client.delete(f"/tasks/{tid}")
assert second.status_code == 404
# final get confirms non‑existence
g = client.get(f"/tasks/{tid}")
assert g.status_code == 404
