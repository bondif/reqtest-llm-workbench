from fastapi.testclient import TestClient
from app.main import app
import json
client = TestClient(app)
# Create a task
create_resp = client.post('/tasks/', json={"title": "Initial", "description": "desc", "completed": false})
assert create_resp.status_code == 201
created = create_resp.json()
assert isinstance(created, dict)
assert "id" in created
task_id = created["id"]
# Update the title
update_resp = client.put(f'/tasks/{task_id}', json={"title": "Updated"})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["title"] == "Updated"
assert updated["description"] == "desc"
assert updated["completed"] is False
# Retrieve the task
get_resp = client.get(f'/tasks/{task_id}')
assert get_resp.status_code == 200
retrieved = get_resp.json()
assert retrieved == updated

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
nonexistent_id = 999999
resp = client.put(f'/tasks/{nonexistent_id}', json={"title": "Nope"})
assert resp.status_code == 404
body = resp.json()
assert isinstance(body, dict)
assert body.get('detail') == f'Task with id {nonexistent_id} not found'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a task with normal title
create = client.post('/tasks/', json={"title": "Tmp", "description": "desc", "completed": false})
assert create.status_code == 201
task = create.json()
task_id = task["id"]
# Update with minimum length title
min_title = "A"
upd = client.put(f'/tasks/{task_id}', json={"title": min_title})
assert upd.status_code == 200
upd_body = upd.json()
assert upd_body["title"] == min_title
# Retrieve and verify
got = client.get(f'/tasks/{task_id}')
assert got.status_code == 200
assert got.json()["title"] == min_title
