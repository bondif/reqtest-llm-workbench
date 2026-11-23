from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
create_resp = client.post('/tasks', json={"title":"tmp","description":"tmp"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
# first delete – should succeed
first_del = client.delete(f'/tasks/{task_id}')
assert first_del.status_code == 200
# second delete – must be idempotent and return 404
second_del = client.delete(f'/tasks/{task_id}')
assert second_del.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# UUID that is syntactically valid but never created
missing_id = '00000000-0000-0000-0000-000000000000'
resp = client.delete(f'/tasks/{missing_id}')
assert resp.status_code == 404

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.delete('/tasks/invalid-id')
assert resp.status_code == 422
