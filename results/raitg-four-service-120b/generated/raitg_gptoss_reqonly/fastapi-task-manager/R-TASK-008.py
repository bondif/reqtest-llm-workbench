from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
payload = {"title": "Sample task", "description": "sample desc"}
post_resp = client.post('/tasks', json=payload)
assert post_resp.status_code == 201
created = post_resp.json()
assert isinstance(created, dict)
assert "id" in created
task_id = created["id"]
# retrieve the same task
get_resp = client.get(f'/tasks/{task_id}')
assert get_resp.status_code == 200
retrieved = get_resp.json()
assert retrieved == {"id": task_id, "title": "Sample task", "description": "sample desc"}

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.get('/tasks/999999')
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task to obtain the smallest possible positive id in this run
payload = {"title": "Boundary task", "description": "boundary test"}
post = client.post('/tasks', json=payload)
assert post.status_code == 201
new = post.json()
valid_id = new["id"]
# valid retrieval (should be 200)
ok = client.get(f'/tasks/{valid_id}')
assert ok.status_code == 200
assert ok.json() == {"id": valid_id, "title": "Boundary task", "description": "boundary test"}
# id just below the valid range
invalid_id = valid_id - 1
bad = client.get(f'/tasks/{invalid_id}')
assert bad.status_code == 404
