from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a baseline task
r = client.post("/tasks", json={"title": "Init", "description": "orig"})
assert r.status_code == 201
task_id = r.json()["id"]
# perform the update
upd = {"title": "Updated", "description": "changed"}
r = client.put(f"/tasks/{task_id}", json=upd)
assert r.status_code == 200
assert r.json() == {"id": task_id, **upd}
# verify persistence with a GET
r = client.get(f"/tasks/{task_id}")
assert r.status_code == 200
assert r.json() == {"id": task_id, **upd}

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# use a very large ID that is unlikely to exist
r = client.put("/tasks/999999", json={"title": "X", "description": "Y"})
assert r.status_code == 404
assert r.json().get("detail") == "Task not found"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a simple task to obtain a valid ID
r = client.post("/tasks", json={"title": "Base", "description": "desc"})
assert r.status_code == 201
task_id = r.json()["id"]
max_len = 255
title_ok = "a" * max_len
# update with title at the maximum allowed length
r = client.put(f"/tasks/{task_id}", json={"title": title_ok, "description": "desc"})
assert r.status_code == 200
assert r.json()["title"] == title_ok
# update with title exceeding the maximum length by one character
title_long = "a" * (max_len + 1)
r = client.put(f"/tasks/{task_id}", json={"title": title_long, "description": "desc"})
assert r.status_code == 422
