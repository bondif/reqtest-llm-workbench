from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a baseline task
create_resp = client.post('/tasks', json={"title": "Initial", "description": "Desc", "completed": False})
assert create_resp.status_code == 201
orig = create_resp.json()
assert isinstance(orig.get('id'), int)
task_id = orig['id']
# perform a valid update
update_body = {"title": "Updated", "description": "New desc", "completed": True}
upd_resp = client.put(f'/tasks/{task_id}', json=update_body)
assert upd_resp.status_code == 200
updated = upd_resp.json()
assert updated['id'] == task_id
assert updated['title'] == "Updated"
assert updated['description'] == "New desc"
assert updated['completed'] is True

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a baseline task
create_resp = client.post('/tasks', json={"title": "Base", "description": "Desc", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()['id']
# send an invalid update (missing required 'title')
invalid_body = {"description": "No title", "completed": True}
bad_resp = client.put(f'/tasks/{task_id}', json=invalid_body)
assert bad_resp.status_code == 422
err = bad_resp.json()
assert isinstance(err, dict)
assert 'detail' in err
# ensure the validation error mentions the missing field
assert any('title' in d.get('loc', []) for d in err['detail'])

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a baseline task
create_resp = client.post('/tasks', json={"title": "Start", "description": "Desc", "completed": False})
assert create_resp.status_code == 201
task_id = create_resp.json()['id']
# boundary title of length 255
max_len_title = 'a' * 255
update_body = {"title": max_len_title, "description": "Boundary test", "completed": False}
upd_resp = client.put(f'/tasks/{task_id}', json=update_body)
assert upd_resp.status_code == 200
updated = upd_resp.json()
assert updated['title'] == max_len_title
assert len(updated['title']) == 255
