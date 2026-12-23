from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

create_resp = client.post("/tasks", json={"title": "Task to delete", "description": "desc"})
assert create_resp.status_code in (200, 201), f"Setup failed: {create_resp.status_code}"
task_id = create_resp.json()["id"]

del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code in (200, 204), f"Expected 200 or 204, got {del_resp.status_code}"
if del_resp.status_code == 200:
    body = del_resp.json()
    assert body == {"ok": True}, f"Expected {{\"ok\": true}}, got {body}"
else:
    assert del_resp.content == b"" or del_resp.content is not None


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

del_resp = client.delete("/tasks/999999")
assert del_resp.status_code == 404, f"Expected 404, got {del_resp.status_code}"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

del_resp = client.delete("/tasks/0")
assert 400 <= del_resp.status_code <= 499, (
    f"Expected 4xx for task_id=0, got {del_resp.status_code}"
)


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

create_resp = client.post("/tasks", json={"title": "Double delete task", "description": "x"})
assert create_resp.status_code in (200, 201), f"Setup failed: {create_resp.status_code}"
task_id = create_resp.json()["id"]

first = client.delete(f"/tasks/{task_id}")
assert first.status_code in (200, 204), f"First delete: expected 200/204, got {first.status_code}"
if first.status_code == 200:
    assert first.json() == {"ok": True}, f"First delete body mismatch: {first.json()}"

second = client.delete(f"/tasks/{task_id}")
assert second.status_code == 404, f"Second delete: expected 404, got {second.status_code}"


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

del_resp = client.delete("/tasks/abc")
assert del_resp.status_code == 422, (
    f"Expected 422 for non-integer task_id, got {del_resp.status_code}"
)
body = del_resp.json()
assert "detail" in body, f"Expected 'detail' key in 422 body, got {body}"
