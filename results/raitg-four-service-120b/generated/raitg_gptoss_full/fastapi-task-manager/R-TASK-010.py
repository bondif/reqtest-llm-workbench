from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
create_resp = client.post("/tasks/", json={"title":"Init","description":"Desc","completed":False})
assert create_resp.status_code == 201
task = create_resp.json()
task_id = task["id"]
# update mutable fields
upd_resp = client.put(f"/tasks/{task_id}", json={"title":"Updated","completed":True})
assert upd_resp.status_code == 200
upd = upd_resp.json()
assert upd["id"] == task_id
assert upd["title"] == "Updated"
assert upd["completed"] is True
assert upd["description"] == "Desc"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# attempt to update non‑existent task
resp = client.put("/tasks/999999", json={"title":"Nope"})
assert resp.status_code == 404
detail = resp.json()["detail"]
assert "not found" in detail

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

max_title = "a" * 100
create = client.post("/tasks/", json={"title":max_title,"description":"BVA","completed":False})
assert create.status_code == 201
tid = create.json()["id"]
new_title = "b" * 100
upd = client.put(f"/tasks/{tid}", json={"title":new_title})
assert upd.status_code == 200
assert upd.json()["title"] == new_title
