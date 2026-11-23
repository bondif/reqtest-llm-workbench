from fastapi.testclient import TestClient
from app.main import app
import json
client = TestClient(app)
# Create a task
payload = {"title": "Persistence Test", "description": "to be deleted", "completed": false}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
body = resp.json()
assert isinstance(body, dict)
assert 'id' in body and isinstance(body['id'], int)
task_id = body['id']
# Delete the task
del_resp = client.delete(f'/tasks/{task_id}')
assert del_resp.status_code == 204
assert del_resp.content == b''
# Verify GET now returns 404
get_resp = client.get(f'/tasks/{task_id}')
assert get_resp.status_code == 404
msg = get_resp.json()
assert isinstance(msg, dict)
assert msg.get('detail') == f'Task with id {task_id} not found'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
nonexistent_id = 9999
resp = client.delete(f'/tasks/{nonexistent_id}')
assert resp.status_code == 404
msg = resp.json()
assert isinstance(msg, dict)
assert msg.get('detail') == f'Task with id {nonexistent_id} not found'

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a new task
payload = {"title": "Double Delete", "description": "state test", "completed": false}
create_resp = client.post('/tasks/', json=payload)
assert create_resp.status_code == 201
task = create_resp.json()
assert isinstance(task, dict) and isinstance(task.get('id'), int)
task_id = task['id']
# First delete should succeed
first_del = client.delete(f'/tasks/{task_id}')
assert first_del.status_code == 204
assert first_del.content == b''
# Second delete should fail with 404
second_del = client.delete(f'/tasks/{task_id}')
assert second_del.status_code == 404
detail = second_del.json()
assert isinstance(detail, dict)
assert detail.get('detail') == f'Task with id {task_id} not found'
