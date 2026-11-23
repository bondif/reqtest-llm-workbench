from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a baseline task
create_resp = client.post('/tasks', json={"title": "Sample", "description": "Desc"})
assert create_resp.status_code == 201
task_id = create_resp.json()["id"]
payload = {"title": "Sample", "description": "Desc", "completed": False}
# first idempotent PUT
put1 = client.put(f'/tasks/{task_id}', json=payload)
assert put1.status_code == 200
assert put1.json() == {"id": task_id, **payload}
# repeat same PUT
put2 = client.put(f'/tasks/{task_id}', json=payload)
assert put2.status_code == 200
assert put2.json() == {"id": task_id, **payload}
# final GET to verify terminal state
get_resp = client.get(f'/tasks/{task_id}')
assert get_resp.status_code == 200
assert get_resp.json() == {"id": task_id, **payload}

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# non‑existent task id
bad_id = 999999
resp_not_found = client.put(f'/tasks/{bad_id}', json={"title": "X", "description": "Y"})
assert resp_not_found.status_code == 404
# malformed payload (missing 'title')
# first create a valid task to obtain a real id
create = client.post('/tasks', json={"title": "Tmp", "description": "Tmp"})
assert create.status_code == 201
real_id = create.json()["id"]
resp_invalid = client.put(f'/tasks/{real_id}', json={"description": "Only desc"})
assert resp_invalid.status_code == 422

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create task to get an id
create = client.post('/tasks', json={"title": "Base", "description": "Base"})
assert create.status_code == 201
tid = create.json()["id"]
# minimal payload (assuming only 'title' is required for update)
minimal = {"title": "Base"}
put_a = client.put(f'/tasks/{tid}', json=minimal)
assert put_a.status_code == 200
assert put_a.json() == {"id": tid, **minimal}
put_b = client.put(f'/tasks/{tid}', json=minimal)
assert put_b.status_code == 200
assert put_b.json() == {"id": tid, **minimal}
get_final = client.get(f'/tasks/{tid}')
assert get_final.status_code == 200
assert get_final.json() == {"id": tid, **minimal}
