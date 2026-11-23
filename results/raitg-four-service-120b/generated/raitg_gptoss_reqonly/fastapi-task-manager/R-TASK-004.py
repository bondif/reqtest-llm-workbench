from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Ensure a clean state
r = client.delete('/tasks/')
assert r.status_code == 200
# Create first task
r1 = client.post('/tasks/', json={"title": "Task A"})
assert r1.status_code == 201
task1 = r1.json()
# Create second task
r2 = client.post('/tasks/', json={"title": "Task B"})
assert r2.status_code == 201
task2 = r2.json()
# Retrieve all tasks
r = client.get('/tasks/')
assert r.status_code == 200
tasks = r.json()
assert isinstance(tasks, list)
assert tasks == [task1, task2]

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# No need to modify store for this negative path
r = client.get('/tasks/?limit=abc')
assert r.status_code == 422
# Verify FastAPI validation error structure contains detail about 'limit'
json_body = r.json()
assert isinstance(json_body, dict)
assert 'detail' in json_body
assert any('limit' in str(item) for item in json_body['detail'])

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Clean slate
r = client.delete('/tasks/')
assert r.status_code == 200
# Create three tasks
tasks_created = []
for title in ['Task X', 'Task Y', 'Task Z']:
    resp = client.post('/tasks/', json={"title": title})
    assert resp.status_code == 201
    tasks_created.append(resp.json())
# Boundary 1: limit=1 should return only the first task
r1 = client.get('/tasks/?limit=1')
assert r1.status_code == 200
assert r1.json() == [tasks_created[0]]
# Boundary 2: skip=2,limit=1 should return only the third task
r2 = client.get('/tasks/?skip=2&limit=1')
assert r2.status_code == 200
assert r2.json() == [tasks_created[2]]
# Boundary 3: skip beyond list length returns empty array
r3 = client.get('/tasks/?skip=3&limit=1')
assert r3.status_code == 200
assert r3.json() == []
