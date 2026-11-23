from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# create a task
create_resp = client.post('/tasks', json={"title": "sample", "description": "tmp"})
assert create_resp.status_code == 201
created = create_resp.json()
assert isinstance(created, dict)
assert 'id' in created
task_id = created['id']
assert isinstance(task_id, int)
# delete the created task
del_resp = client.delete(f'/tasks/{task_id}')
assert del_resp.status_code == 200


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# use a high id unlikely to exist
unknown_id = 999999
resp = client.delete(f'/tasks/{unknown_id}')
assert resp.status_code == 404


from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
boundary_id = 0
resp = client.delete(f'/tasks/{boundary_id}')
assert resp.status_code == 404
