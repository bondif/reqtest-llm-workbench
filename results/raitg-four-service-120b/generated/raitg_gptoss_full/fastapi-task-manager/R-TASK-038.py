from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a task
create_resp = client.post('/tasks/', json={"title": "Original", "description": "Desc", "completed": false})
assert create_resp.status_code == 201
orig = create_resp.json()
orig_id = orig["id"]
assert orig["title"] == "Original"
# Update with a different id in the payload
update_resp = client.put(f'/tasks/{orig_id}', json={"id": orig_id + 999, "title": "Updated", "completed": true})
assert update_resp.status_code == 200
updated = update_resp.json()
assert updated["id"] == orig_id  # id must stay the same
assert updated["title"] == "Updated"
assert updated["completed"] is True

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Use a high id unlikely to exist
nonexistent_id = 99999
resp = client.put(f'/tasks/{nonexistent_id}', json={"title": "Nope"})
assert resp.status_code == 404
body = resp.json()
assert isinstance(body, dict)
assert "detail" in body
assert f"{nonexistent_id}" in str(body["detail"])

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a task
c = client.post('/tasks/', json={"title": "Boundary", "description": "Test", "completed": false})
assert c.status_code == 201
orig = c.json()
orig_id = orig["id"]
orig_title = orig["title"]
orig_desc = orig["description"]
orig_completed = orig["completed"]
# Update with payload containing only a different id
u = client.put(f'/tasks/{orig_id}', json={"id": orig_id + 1})
assert u.status_code == 200
upd = u.json()
assert upd["id"] == orig_id
assert upd["title"] == orig_title
assert upd["description"] == orig_desc
assert upd["completed"] == orig_completed
