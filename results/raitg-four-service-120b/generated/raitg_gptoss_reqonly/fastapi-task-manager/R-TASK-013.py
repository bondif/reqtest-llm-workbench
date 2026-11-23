from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
resp = client.post("/tasks", json={"title":"t1","description":"d1"})
assert resp.status_code == 201
task_id = resp.json()["id"]
# delete the task
del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code in (200, 204)
if del_resp.status_code == 200:
    assert del_resp.json() == {"ok": True}
else:
    assert del_resp.text == ""

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
nonexistent_id = 999999
resp = client.delete(f"/tasks/{nonexistent_id}")
assert resp.status_code == 404
assert "detail" in resp.json()

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create task
create_resp = client.post("/tasks", json={"title":"b","description":"b"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
# first delete succeeds
first_del = client.delete(f"/tasks/{task_id}")
assert first_del.status_code in (200, 204)
# second delete should fail
second_del = client.delete(f"/tasks/{task_id}")
assert second_del.status_code == 404
assert "detail" in second_del.json()
