from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# create a task
create_resp = client.post('/tasks', json={"title": "orig", "description": "first"})
assert create_resp.status_code == 201
created = create_resp.json()
assert isinstance(created, dict)
assert "id" in created
assert isinstance(created["id"], int)
task_id = created["id"]
# update the same task
update_resp = client.put(f'/tasks/{task_id}', json={"title": "updated", "description": "second"})
assert update_resp.status_code == 200
updated = update_resp.json()
assert isinstance(updated, dict)
assert updated["id"] == task_id
assert updated["title"] == "updated"
assert updated["description"] == "second"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

resp = client.put('/tasks/99999', json={"title": "x", "description": "y"})
assert resp.status_code == 404
assert resp.json() == {"detail": "Task not found"}

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

resp = client.put('/tasks/0', json={"title": "zero", "description": "zero"})
assert resp.status_code == 404
assert resp.json() == {"detail": "Task not found"}
