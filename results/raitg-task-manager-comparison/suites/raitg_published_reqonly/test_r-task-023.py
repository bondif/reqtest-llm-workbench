from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
create_resp = client.post("/tasks", json={"title": "EP delete task", "description": "ep"})
assert create_resp.status_code in (200, 201)
task_id = create_resp.json()["id"]

del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code in (200, 204)

get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
resp = client.delete("/tasks/999999")
assert resp.status_code == 404
body = resp.json()
assert "detail" in body
detail = body["detail"]
assert detail is not None
assert detail != ""

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
create_resp = client.post("/tasks", json={"title": "BVA boundary task", "description": "bva"})
assert create_resp.status_code in (200, 201)
task_id = create_resp.json()["id"]
assert isinstance(task_id, int)
assert task_id >= 1

del_resp = client.delete(f"/tasks/{task_id}")
assert del_resp.status_code in (200, 204)

get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404
assert get_resp.status_code != 200
assert get_resp.status_code != 400

from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
create_resp = client.post("/tasks", json={"title": "STC double delete", "description": "stc"})
assert create_resp.status_code in (200, 201)
task_id = create_resp.json()["id"]

first_del = client.delete(f"/tasks/{task_id}")
assert first_del.status_code in (200, 204)

second_del = client.delete(f"/tasks/{task_id}")
assert second_del.status_code == 404
assert second_del.status_code != 200
assert second_del.status_code != 204

get_resp = client.get(f"/tasks/{task_id}")
assert get_resp.status_code == 404