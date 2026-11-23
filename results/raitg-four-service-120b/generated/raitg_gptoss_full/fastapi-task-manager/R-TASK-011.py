from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task
create_resp = client.post('/tasks/', json={"title":"Initial","description":"First","completed":false})
assert create_resp.status_code == 201, f'expected 201, got {create_resp.status_code}'
task = create_resp.json()
task_id = task["id"]

# update the task
update_resp = client.put(f'/tasks/{task_id}', json={"title":"Updated","description":"Changed","completed":true})
assert update_resp.status_code == 200, f'expected 200, got {update_resp.status_code}'
updated = update_resp.json()
assert updated["id"] == task_id
assert updated["title"] == "Updated"
assert updated["description"] == "Changed"
assert updated["completed"] is True
assert "created_at" in updated
assert "updated_at" in updated

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

nonexistent_id = 999999
resp = client.put(f'/tasks/{nonexistent_id}', json={"title":"X","description":"Y","completed":false})
assert resp.status_code == 404, f'expected 404, got {resp.status_code}'
assert resp.json()["detail"] == f'Task with id {nonexistent_id} not found'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# create a task to get a known id
create_resp = client.post('/tasks/', json={"title":"B","description":"Boundary","completed":false})
assert create_resp.status_code == 201, f'expected 201, got {create_resp.status_code}'
base_task = create_resp.json()
base_id = base_task["id"]
boundary_id = base_id + 1  # just beyond existing max

# attempt update on the boundary id
resp = client.put(f'/tasks/{boundary_id}', json={"title":"B2","description":"B2","completed":true})
assert resp.status_code == 404, f'expected 404, got {resp.status_code}'
assert resp.json()["detail"] == f'Task with id {boundary_id} not found'
