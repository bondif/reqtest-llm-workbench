from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
create_resp = client.post("/tasks/", json={"title": "sample", "description": "desc", "completed": false})
assert create_resp.status_code == 201
payload = create_resp.json()
assert isinstance(payload, dict)
assert "id" in payload and isinstance(payload["id"], int)
task_id = payload["id"]
# delete the created task
delete_resp = client.delete(f"/tasks/{task_id}")
assert delete_resp.status_code == 204
assert delete_resp.content == b""

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
unknown_id = 99999
resp = client.delete(f"/tasks/{unknown_id}")
assert resp.status_code == 404
json_body = resp.json()
assert isinstance(json_body, dict)
assert json_body.get("detail") == f"Task with id {unknown_id} not found"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
boundary_id = 0
resp = client.delete(f"/tasks/{boundary_id}")
assert resp.status_code == 404
json_body = resp.json()
assert isinstance(json_body, dict)
assert json_body.get("detail") == f"Task with id {boundary_id} not found"
