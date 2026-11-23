from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task (default completed false)
resp = client.post('/tasks/', json={"title": "Test Task", "description": "desc", "completed": false})
assert resp.status_code == 201
created = resp.json()
task_id = created["id"]
# update completed to true
resp = client.put(f'/tasks/{task_id}', json={"completed": true})
assert resp.status_code == 200
updated = resp.json()
assert updated["id"] == task_id
assert updated["completed"] is True


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
resp = client.post('/tasks/', json={"title": "Tmp", "description": "tmp", "completed": false})
assert resp.status_code == 201
task_id = resp.json()["id"]
# delete the task
resp = client.delete(f'/tasks/{task_id}')
assert resp.status_code == 204
# attempt update on now‑missing task
resp = client.put(f'/tasks/{task_id}', json={"completed": true})
assert resp.status_code == 404
assert resp.json()["detail"] == f"Task with id {task_id} not found"


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create task (completed defaults false)
resp = client.post('/tasks/', json={"title": "BVA Task", "description": "bva", "completed": false})
assert resp.status_code == 201
created = resp.json()
task_id = created["id"]
assert created["completed"] is False
# explicit false update (boundary value)
resp = client.put(f'/tasks/{task_id}', json={"completed": false})
assert resp.status_code == 200
updated = resp.json()
assert updated["id"] == task_id
assert updated["completed"] is False
