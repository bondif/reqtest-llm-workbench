from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# create a known set of tasks
ids = []
for i in range(5):
    r = client.post('/tasks/', json={"title": f'task{i}'})
    assert r.status_code == 201
    ids.append(r.json()['id'])

skip = 1
limit = 2
r = client.get(f'/tasks/?skip={skip}&limit={limit}')
assert r.status_code == 200
payload = r.json()
assert isinstance(payload, list)
assert len(payload) == limit
assert [item['id'] for item in payload] == ids[skip:skip+limit]

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# non-integer skip should trigger validation error
r = client.get('/tasks/?skip=abc&limit=2')
assert r.status_code == 422

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
# ensure there is at least one task
r = client.post('/tasks/', json={"title": "boundary"})
assert r.status_code == 201
first_id = r.json()['id']
# limit=0 should yield empty list
r0 = client.get('/tasks/?skip=0&limit=0')
assert r0.status_code == 200
payload0 = r0.json()
assert isinstance(payload0, list)
assert len(payload0) == 0
# limit=1 should yield exactly the first task
r1 = client.get('/tasks/?skip=0&limit=1')
assert r1.status_code == 200
payload1 = r1.json()
assert isinstance(payload1, list)
assert len(payload1) == 1
assert payload1[0]['id'] == first_id
