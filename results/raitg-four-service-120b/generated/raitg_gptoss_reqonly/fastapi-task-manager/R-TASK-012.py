from fastapi.testclient import TestClient
client = TestClient(app)
# create a baseline task
create_resp = client.post("/tasks", json={"title":"Original","description":"Desc"})
assert create_resp.status_code == 201
task = create_resp.json()
assert "id" in task
task_id = task["id"]
# perform partial update (only title)
upd_resp = client.put(f"/tasks/{task_id}", json={"title":"Updated"})
assert upd_resp.status_code == 200
updated = upd_resp.json()
assert updated["id"] == task_id
assert updated["title"] == "Updated"
assert updated["description"] == "Desc"


from fastapi.testclient import TestClient
client = TestClient(app)
nonexistent_id = 99999
resp = client.put(f"/tasks/{nonexistent_id}", json={"title":"X"})
assert resp.status_code == 404


from fastapi.testclient import TestClient
client = TestClient(app)
# create a baseline task
create_resp = client.post("/tasks", json={"title":"Boundary","description":"BDesc"})
assert create_resp.status_code == 201
task = create_resp.json()
assert "id" in task
task_id = task["id"]
# send empty payload (boundary case)
resp = client.put(f"/tasks/{task_id}", json={})
assert resp.status_code == 200
result = resp.json()
assert result["id"] == task_id
assert result["title"] == "Boundary"
assert result["description"] == "BDesc"
