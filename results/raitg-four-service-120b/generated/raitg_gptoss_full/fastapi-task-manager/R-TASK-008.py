from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Test Task", "description": "Desc", "completed": False}
post_resp = client.post("/tasks/", json=payload)
assert post_resp.status_code == 201
created = post_resp.json()
task_id = created["id"]
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 200
retrieved = get_resp.json()
assert retrieved["id"] == task_id
assert retrieved["title"] == payload["title"]
assert retrieved["description"] == payload["description"]
assert retrieved["completed"] == payload["completed"]
assert isinstance(retrieved["created_at"], str)

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
nonexistent_id = 999999
resp = client.get(f"/tasks/{nonexistent_id}")
assert resp.status_code == 404
body = resp.json()
assert body["detail"] == f"Task with id {nonexistent_id} not found"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
payload = {"title": "Temp", "description": "Will be deleted", "completed": True}
post_resp = client.post("/tasks/", json=payload)
assert post_resp.status_code == 201
task_id = post_resp.json()["id"]
delete_resp = client.delete(f"/tasks/{task_id}")
assert delete_resp.status_code == 204
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404
assert get_resp.json()["detail"] == f"Task with id {task_id} not found"
