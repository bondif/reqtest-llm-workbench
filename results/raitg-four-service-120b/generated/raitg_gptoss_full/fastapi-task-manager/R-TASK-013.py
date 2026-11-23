from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
resp = client.post("/tasks/", json={"title": "tmp", "description": "tmp", "completed": False})
assert resp.status_code == 201
task_id = resp.json()["id"]
# delete the task
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code == 204
assert del_resp.content == b""
# verify deletion
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404
assert get_resp.json()["detail"] == f"Task with id {task_id} not found"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
nonexistent_id = 999999
resp = client.delete(f"/tasks/{nonexistent_id}")
assert resp.status_code == 404
assert resp.json()["detail"] == f"Task with id {nonexistent_id} not found"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create task
resp = client.post("/tasks/", json={"title": "boundary", "description": "test", "completed": False})
assert resp.status_code == 201
tid = resp.json()["id"]
# first delete – should succeed
first = client.delete(f"/tasks/{tid}")
assert first.status_code == 204
# second delete – should fail
second = client.delete(f"/tasks/{tid}")
assert second.status_code == 404
assert second.json()["detail"] == f"Task with id {tid} not found"
