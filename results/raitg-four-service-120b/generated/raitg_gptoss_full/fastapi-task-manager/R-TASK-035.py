from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Clear any existing tasks
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

# Create first task
t1 = {"title": "Task One", "description": "First", "completed": False}
r1 = client.post("/tasks/", json=t1)
assert r1.status_code == 201
id1 = r1.json()["id"]

# Create second task
t2 = {"title": "Task Two", "description": "Second", "completed": True}
r2 = client.post("/tasks/", json=t2)
assert r2.status_code == 201
id2 = r2.json()["id"]

# Delete both tasks
d1 = client.delete(f"/tasks/{id1}")
assert d1.status_code == 204
d2 = client.delete(f"/tasks/{id2}")
assert d2.status_code == 204

# Verify empty list
get_resp = client.get("/tasks/")
assert get_resp.status_code == 200
assert get_resp.json() == []

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Clear any existing tasks
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

# Create a single task
task = {"title": "Solo", "description": "Only one", "completed": False}
r = client.post("/tasks/", json=task)
assert r.status_code == 201
tid = r.json()["id"]

# Delete the task
del_resp = client.delete(f"/tasks/{tid}")
assert del_resp.status_code == 204

# Verify empty list
get_resp = client.get("/tasks/")
assert get_resp.status_code == 200
assert get_resp.json() == []

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Clear any existing tasks
resp = client.get("/tasks/")
assert resp.status_code == 200
for t in resp.json():
    del_resp = client.delete(f"/tasks/{t['id']}")
    assert del_resp.status_code == 204

# Confirm empty list
empty = client.get("/tasks/")
assert empty.status_code == 200
assert empty.json() == []

# Attempt to delete a non‑existent task
bad_del = client.delete("/tasks/9999")
assert bad_del.status_code == 404

# Create a valid task to ensure system still works
task = {"title": "Valid", "description": "After bad delete", "completed": False}
post_resp = client.post("/tasks/", json=task)
assert post_resp.status_code == 201

# Verify the newly created task exists
get_resp = client.get("/tasks/")
assert get_resp.status_code == 200
data = get_resp.json()
assert len(data) == 1
assert data[0]["title"] == "Valid"
