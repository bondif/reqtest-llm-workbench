from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

payload = {"title": "Sample", "description": "Desc"}
post_resp = client.post("/tasks", json=payload)
assert post_resp.status_code == 201
post_data = post_resp.json()
assert isinstance(post_data.get("id"), int)
task_id = post_data["id"]
get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 200
assert get_resp.json() == {"id": task_id, "title": "Sample", "description": "Desc"}

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

unknown_id = 999999
resp = client.get(f"/tasks/{unknown_id}")
assert resp.status_code == 404
assert resp.json() == {"detail": "Task not found"}

from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

large_id = 2**31 - 1
resp = client.get(f"/tasks/{large_id}")
assert resp.status_code == 404
assert resp.json() == {"detail": "Task not found"}
