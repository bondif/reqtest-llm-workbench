from fastapi.testclient import TestClient
from app.main import app
import json
client = TestClient(app)
# Create a task
payload = {"title": "Sample", "description": "Demo", "completed": False}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
created = resp.json()
assert created["title"] == "Sample"
assert created["description"] == "Demo"
assert created["completed"] is False
assert isinstance(created["id"], int)
# Retrieve the task
task_id = created["id"]
resp = client.get(f'/tasks/{task_id}')
assert resp.status_code == 200
data = resp.json()
assert data == created


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a task to obtain a valid id
payload = {"title": "Tmp", "description": "Tmp", "completed": False}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
task_id = resp.json()["id"]
# Unsupported POST on the detail endpoint
resp = client.post(f'/tasks/{task_id}', json={})
assert resp.status_code == 405
# FastAPI includes an "Allow" header listing supported methods; verify it contains GET, PUT, DELETE
allow = resp.headers.get('allow')
assert allow is not None
for method in ["GET", "PUT", "DELETE"]:
    assert method in allow


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Create a task
payload = {"title": "HeadTest", "description": "", "completed": False}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
task_id = resp.json()["id"]
# HEAD request (boundary: implicit method)
resp = client.head(f'/tasks/{task_id}')
assert resp.status_code == 200
# FastAPI returns no content for HEAD
assert resp.content == b''
